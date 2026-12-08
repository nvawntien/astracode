package postgres

// Candidate only: no composition installs this decorator before focused event-owner review.
import (
	"bytes"
	"context"
	"errors"

	"github.com/jackc/pgx/v5"
	"go-judge-system/services/notification/internal/application/port/outbound"
	"go-judge-system/services/notification/internal/domain"
	"go-judge-system/services/notification/internal/domain/entity"
)

// ConflictHoldingStore satisfies the existing port without introducing a disposition category.
// The caller MUST treat every returned error as unresolved and never call Frontier.Durable for it.
type ConflictHoldingStore struct{ Store *Store }

func (s ConflictHoldingStore) held(ctx context.Context, p entity.Position) error {
	if s.Store == nil || s.Store.Pool == nil {
		return domain.ErrUnavailable
	}
	var held bool
	if err := s.Store.Pool.QueryRow(ctx, `SELECT EXISTS(SELECT 1 FROM event_conflict_incidents WHERE topic=$1 AND partition=$2 AND offset_value=$3)`, p.Topic, p.Partition, p.Offset).Scan(&held); err != nil {
		return domain.ErrUnavailable
	}
	if held {
		return domain.ErrConflict
	}
	return nil
}
func (s ConflictHoldingStore) RecordDisposition(ctx context.Context, d entity.Disposition) error {
	if err := s.held(ctx, d.Position); err != nil {
		return err
	}
	return s.Store.RecordDisposition(ctx, d)
}
func (s ConflictHoldingStore) ApplyFactOnce(ctx context.Context, f entity.Fact, e []entity.Effect, d entity.Disposition) (entity.CommitResult, error) {
	if err := s.held(ctx, d.Position); err != nil {
		return entity.CommitResult{}, err
	}
	result, err := s.Store.ApplyFactOnce(ctx, f, e, d)
	if !errors.Is(err, domain.ErrConflict) {
		return result, err
	}
	// The rejected effect transaction has rolled back before this independent diagnostic write.
	var accepted []byte
	readErr := s.Store.Pool.QueryRow(ctx, `SELECT known_digest FROM event_receipts WHERE source=$1 AND event_id=$2`, f.Source, f.ID).Scan(&accepted)
	if errors.Is(readErr, pgx.ErrNoRows) {
		return result, err
	}
	if readErr != nil {
		return result, errors.Join(domain.ErrConflict, domain.ErrUnavailable)
	}
	if bytes.Equal(accepted, f.Digest[:]) {
		return result, err
	} // A different writer error, not a known-field collision.
	tag, writeErr := s.Store.Pool.Exec(ctx, `INSERT INTO event_conflict_incidents(topic,partition,offset_value,value_digest,accepted_known_digest,incoming_known_digest,first_seen_at)
 VALUES($1,$2,$3,$4,$5,$6,$7) ON CONFLICT(topic,partition,offset_value) DO UPDATE SET first_seen_at=event_conflict_incidents.first_seen_at
 WHERE event_conflict_incidents.value_digest=EXCLUDED.value_digest AND event_conflict_incidents.accepted_known_digest=EXCLUDED.accepted_known_digest AND event_conflict_incidents.incoming_known_digest=EXCLUDED.incoming_known_digest`, d.Position.Topic, d.Position.Partition, d.Position.Offset, d.Digest[:], accepted, f.Digest[:], d.SeenAt)
	if writeErr != nil {
		return result, errors.Join(domain.ErrConflict, domain.ErrUnavailable)
	}
	if tag.RowsAffected() != 1 {
		return result, domain.ErrConflict
	}
	return result, domain.ErrConflict // Incident durability NEVER makes the broker record complete.
}

var _ outbound.EffectUnitOfWork = ConflictHoldingStore{}
