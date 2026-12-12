package postgres

import (
	"context"
	"crypto/sha256"
	"encoding/json"
	"strconv"

	"go-judge-system/pkg/outbox"
	op "go-judge-system/services/submission/internal/domain/contestoperation"
	"gorm.io/gorm"
)

// Called after Enqueue on the very same managed transaction. No network work
// follows this short serialization point. Only qualifying transitions contend.
func insertPracticeFact(ctx context.Context, managed *gorm.DB, submissionID int64, attemptID, eventID string) error {
	result := managed.WithContext(ctx).Exec(`WITH next AS (
 UPDATE submission_practice_cursor SET last_position=last_position+1 WHERE singleton RETURNING last_position
 )
 INSERT INTO submission_practice_facts(position,event_id,attempt_id,publication_id,digest)
 SELECT next.last_position,f.event_id,?,p.id,sha256(p.payload)
 FROM next CROSS JOIN outbox_facts f JOIN outbox_publications p ON p.fact_id=f.id
 WHERE f.event_id=? AND f.aggregate_key=? AND f.source=? AND p.destination=? AND p.full_type=? AND p.lane=?`,
		attemptID, eventID, strconv.FormatInt(submissionID, 10), contestJudgedSource, ContestJudgedTopic, ContestJudgedType, ContestJudgedLane)
	if result.Error != nil {
		return outbox.ErrStorage
	}
	if result.RowsAffected != 1 {
		return outbox.ErrInvalid
	}
	return ctx.Err()
}

// QualifiedPracticeFact contains the exact Kafka value. Consumers deduplicate
// by source and event ID and compare the digest on live/recovery overlap.
type QualifiedPracticeFact struct {
	Position                int64
	Key, EventID, AttemptID string
	Value, Digest           []byte
}

type PracticeHistory struct{ primary *gorm.DB }

func NewPracticeHistory(primary *gorm.DB) *PracticeHistory { return &PracticeHistory{primary} }

// Start at zero. Advance only through the last successfully applied position.
// An empty page indicates the current tail, never historical completeness.
func (h *PracticeHistory) ReadQualifiedPracticeFacts(ctx context.Context, after int64, limit int) ([]QualifiedPracticeFact, error) {
	if after < 0 || limit < 1 || limit > 100 {
		return nil, op.ErrInvalid
	}
	if err := ctx.Err(); err != nil {
		return nil, err
	}
	var rows []QualifiedPracticeFact
	result := h.primary.WithContext(ctx).Raw(`SELECT q.position,q.event_id,q.attempt_id,q.digest,p.message_key AS key,p.payload AS value
 FROM submission_practice_facts q JOIN outbox_publications p ON p.id=q.publication_id
 WHERE q.position>? ORDER BY q.position LIMIT ?`, after, limit).Scan(&rows)
	if result.Error != nil {
		return nil, op.ErrUnavailable
	}
	for i, row := range rows {
		var event contestJudgedEnvelope
		if row.Position != after+int64(i)+1 || len(row.Digest) != sha256.Size || sha256.Sum256(row.Value) != [sha256.Size]byte(row.Digest) ||
			json.Unmarshal(row.Value, &event) != nil || event.ID != row.EventID || event.Source != contestJudgedSource || event.Type != ContestJudgedType ||
			event.Subject != row.Key || strconv.FormatInt(event.Data.SubmissionID, 10) != row.Key || event.Data.AttemptID != row.AttemptID ||
			event.Data.ContestID != "" || event.Data.AdmittedAt != "" || event.Data.Verdict != "accepted" || event.Data.Track != "dsa" {
			return nil, op.ErrUnavailable
		}
	}
	if err := ctx.Err(); err != nil {
		return nil, err
	}
	return rows, nil
}
