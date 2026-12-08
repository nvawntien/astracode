package postgres

// Candidate only: no composition installs this decorator before focused event-owner review.
import (
	"bytes"
	"context"
	"encoding/hex"
	"errors"
	"github.com/jackc/pgx/v5"
	"go-judge-system/services/notification/internal/application/port/outbound"
	"go-judge-system/services/notification/internal/domain"
	"go-judge-system/services/notification/internal/domain/entity"
)

// ConflictHoldingStore preserves the frozen port. An incident NEVER makes a record durable for acknowledgement.
type ConflictHoldingStore struct {
	Store *Store
	// Owner-authorized maintenance composition pins a reviewed decoder+schema artifact digest.
	// Ordinary runtime sessions are denied even when this pin/custom GUC matches. Never broker-controlled.
	// Zero (the default) disables controlled recovery even if an operator attestation exists.
	DecoderRevision [32]byte
}

func lockCandidatePosition(ctx context.Context, tx pgx.Tx, p entity.Position) error {
	if p.Topic == "" || p.Partition < 0 || p.Offset < 0 {
		return domain.ErrConflict
	}
	_, err := tx.Exec(ctx, `SELECT notification_lock_position($1,$2,$3)`, p.Topic, p.Partition, p.Offset)
	return digestCandidateErrorOrNil(err)
}
func heldCandidatePosition(ctx context.Context, tx pgx.Tx, p entity.Position) error {
	var held bool
	if err := tx.QueryRow(ctx, `SELECT EXISTS(SELECT 1 FROM event_conflict_incidents WHERE topic=$1 AND partition=$2 AND offset_value=$3)`, p.Topic, p.Partition, p.Offset).Scan(&held); err != nil {
		return domain.ErrUnavailable
	}
	if held {
		return domain.ErrConflict
	}
	return nil
}
func (s ConflictHoldingStore) RecordDisposition(ctx context.Context, d entity.Disposition) error {
	if s.Store == nil || s.Store.Pool == nil {
		return domain.ErrUnavailable
	}
	if d.Category == "completed" {
		return domain.ErrConflict
	}
	tx, err := s.Store.Pool.BeginTx(ctx, pgx.TxOptions{IsoLevel: pgx.ReadCommitted})
	if err != nil {
		return domain.ErrUnavailable
	}
	defer rollback(tx)
	if err = lockCandidatePosition(ctx, tx, d.Position); err != nil {
		return err
	}
	if err = heldCandidatePosition(ctx, tx, d.Position); err != nil {
		return err
	}
	if err = disposition(ctx, tx, d); err != nil {
		return digestCandidateError(err)
	}
	if err = tx.Commit(ctx); err != nil {
		return domain.ErrUnavailable
	}
	return nil
}
func (s ConflictHoldingStore) ApplyFactOnce(ctx context.Context, f entity.Fact, e []entity.Effect, d entity.Disposition) (entity.CommitResult, error) {
	if s.Store == nil || s.Store.Pool == nil {
		return entity.CommitResult{}, domain.ErrUnavailable
	}
	tx, err := s.Store.Pool.BeginTx(ctx, pgx.TxOptions{IsoLevel: pgx.ReadCommitted})
	if err != nil {
		return entity.CommitResult{}, domain.ErrUnavailable
	}
	defer rollback(tx)
	if err = lockCandidatePosition(ctx, tx, d.Position); err != nil {
		return entity.CommitResult{}, err
	}
	if err = heldCandidatePosition(ctx, tx, d.Position); err != nil {
		if !errors.Is(err, domain.ErrConflict) || s.DecoderRevision == ([32]byte{}) {
			return entity.CommitResult{}, err
		}
		var authorized bool
		if err = tx.QueryRow(ctx, `SELECT EXISTS(SELECT 1 FROM event_conflict_recoveries r JOIN event_conflict_incidents i USING(topic,partition,offset_value)
 JOIN event_receipts original ON original.source=r.accepted_source AND original.event_id=r.accepted_event_id
 WHERE r.topic=$1 AND r.partition=$2 AND r.offset_value=$3 AND r.decoder_sha256=$4
 AND r.accepted_source=$5 AND r.accepted_event_id=$6 AND i.value_digest=$7
 AND i.accepted_known_digest=$8 AND original.known_digest=$8 AND pg_has_role(session_user,(SELECT relowner FROM pg_catalog.pg_class WHERE oid='public.event_conflict_recoveries'::regclass),'MEMBER'))`, d.Position.Topic, d.Position.Partition, d.Position.Offset, s.DecoderRevision[:], f.Source, f.ID, d.Digest[:], f.Digest[:]).Scan(&authorized); err != nil {
			return entity.CommitResult{}, domain.ErrUnavailable
		}
		if !authorized {
			return entity.CommitResult{}, domain.ErrConflict
		}
		if _, err = tx.Exec(ctx, `SELECT set_config('notification.reviewed_decoder_sha256',$1,true)`, hex.EncodeToString(s.DecoderRevision[:])); err != nil {
			return entity.CommitResult{}, domain.ErrUnavailable
		}
	}
	// The outer transaction retains the position lock while a rejected fact/effect savepoint rolls back.
	effectTx, err := tx.Begin(ctx)
	if err != nil {
		return entity.CommitResult{}, domain.ErrUnavailable
	}
	result, err := s.Store.applyFactTx(ctx, effectTx, f, e, d)
	if err == nil {
		if err = effectTx.Commit(ctx); err != nil {
			return entity.CommitResult{}, domain.ErrUnavailable
		}
		if err = tx.Commit(ctx); err != nil {
			return entity.CommitResult{}, domain.ErrUnavailable
		}
		return result, nil
	}
	if rollbackErr := effectTx.Rollback(ctx); rollbackErr != nil {
		return entity.CommitResult{}, domain.ErrUnavailable
	}
	if !errors.Is(err, domain.ErrConflict) {
		return result, digestCandidateError(err)
	}
	var accepted []byte
	readErr := tx.QueryRow(ctx, `SELECT known_digest FROM event_receipts WHERE source=$1 AND event_id=$2`, f.Source, f.ID).Scan(&accepted)
	if errors.Is(readErr, pgx.ErrNoRows) {
		return result, domain.ErrConflict
	}
	if readErr != nil {
		return result, errors.Join(domain.ErrConflict, domain.ErrUnavailable)
	}
	if bytes.Equal(accepted, f.Digest[:]) {
		return result, domain.ErrConflict
	}
	tag, writeErr := tx.Exec(ctx, `INSERT INTO event_conflict_incidents(topic,partition,offset_value,value_digest,accepted_known_digest,incoming_known_digest,first_seen_at)
 VALUES($1,$2,$3,$4,$5,$6,$7) ON CONFLICT(topic,partition,offset_value) DO UPDATE SET first_seen_at=event_conflict_incidents.first_seen_at
 WHERE event_conflict_incidents.value_digest=EXCLUDED.value_digest AND event_conflict_incidents.accepted_known_digest=EXCLUDED.accepted_known_digest AND event_conflict_incidents.incoming_known_digest=EXCLUDED.incoming_known_digest`, d.Position.Topic, d.Position.Partition, d.Position.Offset, d.Digest[:], accepted, f.Digest[:], d.SeenAt)
	if writeErr != nil || tag.RowsAffected() != 1 {
		return result, errors.Join(domain.ErrConflict, domain.ErrUnavailable)
	}
	if err = tx.Commit(ctx); err != nil {
		return result, errors.Join(domain.ErrConflict, domain.ErrUnavailable)
	}
	return result, domain.ErrConflict
}
func digestCandidateErrorOrNil(err error) error {
	if err == nil {
		return nil
	}
	return digestCandidateError(err)
}

var _ outbound.EffectUnitOfWork = ConflictHoldingStore{}
