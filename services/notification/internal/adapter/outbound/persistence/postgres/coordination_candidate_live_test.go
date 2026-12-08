package postgres

// Prepared owning SQL tests, NOT registered/executed under any consumed resource window.
import (
	"context"
	"os"
	"strings"
	"testing"
	"time"

	"github.com/google/uuid"
	"github.com/jackc/pgx/v5"
)

func candidateSQLTx(t *testing.T) (context.Context, pgx.Tx) {
	t.Helper()
	if os.Getenv("NOTIFICATION_CANDIDATE_SQL") != "1" {
		t.Skip("candidate migration needs focused approval and separate resource authorization")
	}
	ctx, pool := invariantPool(t, true)
	tx, err := pool.Begin(ctx)
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { rollback(tx) })
	data := candidateArtifact(t, "00003_digest_coordination.sql")
	up := strings.Split(strings.Split(string(data), "-- +goose Up")[1], "-- +goose Down")[0]
	if _, err = tx.Exec(ctx, up); err != nil {
		t.Fatal(err)
	}
	return ctx, tx
}
func candidateBatch(t *testing.T, ctx context.Context, tx pgx.Tx) (string, time.Time, time.Time) {
	t.Helper()
	date := "2026-12-08"
	due, cutoff, _, _ := digestWindow(date)
	if _, err := tx.Exec(ctx, `INSERT INTO digest_batches(batch_date,due_at,cutoff_at,status) VALUES($1,$2,$3,'pending')`, date, due, cutoff); err != nil {
		t.Fatal(err)
	}
	return date, due, cutoff
}
func candidateReject(t *testing.T, ctx context.Context, tx pgx.Tx, query string, args ...any) {
	t.Helper()
	save, err := tx.Begin(ctx)
	if err != nil {
		t.Fatal(err)
	}
	defer rollback(save)
	_, err = save.Exec(ctx, query, args...)
	expectSQL(t, err, "23514", "23503", "23505")
}
func TestDigestCandidateRequestBudgetSQL(t *testing.T) {
	ctx, tx := candidateSQLTx(t)
	date, due, _ := candidateBatch(t, ctx, tx)
	id := DigestRequestID(date, "counts")
	if _, err := tx.Exec(ctx, `INSERT INTO digest_requests(batch_date,source_kind,request_id) VALUES($1,'counts',$2)`, date, id); err != nil {
		t.Fatal(err)
	}
	// A durable request with no reply is valid; half-filled/expired evidence is not.
	candidateReject(t, ctx, tx, `UPDATE digest_requests SET snapshot_id=$2 WHERE request_id=$1`, id, uuid.New())
	candidateReject(t, ctx, tx, `INSERT INTO digest_requests(batch_date,source_kind,request_id) VALUES($1,'counts',$2)`, date, uuid.New())
	key := make([]byte, 32)
	if _, err := tx.Exec(ctx, `INSERT INTO digest_rpc_operations(request_id,page_key,page_token) VALUES($1,$2,'')`, id, key); err != nil {
		t.Fatal(err)
	}
	if _, err := tx.Exec(ctx, `UPDATE digest_rpc_operations SET calls=1,window_calls=1,window_started_at=$2 WHERE request_id=$1`, id, due); err != nil {
		t.Fatal(err)
	}
	candidateReject(t, ctx, tx, `UPDATE digest_rpc_operations SET calls=0,window_calls=0,window_started_at=NULL WHERE request_id=$1`, id)
	candidateReject(t, ctx, tx, `UPDATE digest_rpc_operations SET calls=2,window_calls=1,window_started_at=$2 WHERE request_id=$1`, id, due.Add(time.Second))
	candidateReject(t, ctx, tx, `UPDATE digest_requests SET request_id=$2 WHERE request_id=$1`, id, uuid.New())
}
func TestConflictCandidateImmutableSQL(t *testing.T) {
	ctx, tx := candidateSQLTx(t)
	accepted := make([]byte, 32)
	incoming := make([]byte, 32)
	incoming[0] = 1
	if _, err := tx.Exec(ctx, `INSERT INTO event_conflict_incidents VALUES('astracode.problem.events',0,10,$1,$1,$2,clock_timestamp())`, accepted, incoming); err != nil {
		t.Fatal(err)
	}
	candidateReject(t, ctx, tx, `UPDATE event_conflict_incidents SET value_digest=$1`, incoming)
	candidateReject(t, ctx, tx, `INSERT INTO event_conflict_incidents VALUES('astracode.problem.events',0,11,$1,$1,$1,clock_timestamp())`, accepted)
	candidateReject(t, ctx, tx, `INSERT INTO transport_dispositions(topic,partition,offset_value,value_digest,category,seen_at) VALUES('astracode.problem.events',0,10,$1,'completed',clock_timestamp())`, accepted)
	var count int
	if err := tx.QueryRow(ctx, `SELECT count(*) FROM transport_dispositions WHERE offset_value=10`).Scan(&count); err != nil || count != 0 {
		t.Fatal("incident became a disposition", err)
	}
}
func TestDigestCandidateGenerationBindingSQL(t *testing.T) {
	ctx, tx := candidateSQLTx(t)
	date, due, cutoff := candidateBatch(t, ctx, tx)
	run := uuid.New()
	request := DigestRequestID(date, "counts")
	if _, err := tx.Exec(ctx, `INSERT INTO digest_run_state VALUES($1,1,$2)`, date, run); err != nil {
		t.Fatal(err)
	}
	if _, err := tx.Exec(ctx, `INSERT INTO digest_requests(batch_date,source_kind,request_id) VALUES($1,'counts',$2)`, date, request); err != nil {
		t.Fatal(err)
	}
	candidateReject(t, ctx, tx, `UPDATE digest_requests SET snapshot_id=$2,observed_at=$3,observed_at_submicro=0,expires_at=$4,frozen_at=$3,problem_count=1,quiz_count=0 WHERE request_id=$1`, request, uuid.New(), due, cutoff.Add(time.Second))
	for _, remainder := range []any{nil, int16(-1), int16(1000)} {
		candidateReject(t, ctx, tx, `UPDATE digest_requests SET snapshot_id=$2,observed_at=$3,observed_at_submicro=$5,expires_at=$4,frozen_at=$3,problem_count=1,quiz_count=0 WHERE request_id=$1`, request, uuid.New(), due, cutoff, remainder)
	}
	if _, err := tx.Exec(ctx, `UPDATE digest_requests SET snapshot_id=$2,observed_at=$3,observed_at_submicro=0,expires_at=$4,frozen_at=$3,problem_count=1,quiz_count=0 WHERE request_id=$1`, request, uuid.New(), due, cutoff); err != nil {
		t.Fatal(err)
	}
	candidateReject(t, ctx, tx, `UPDATE digest_requests SET expires_at=$2 WHERE request_id=$1`, request, cutoff.Add(time.Second))
	// No complete directory -> no admitted recipient, regardless of a plausible timestamp/fence.
	candidateReject(t, ctx, tx, `INSERT INTO digest_effect_attempts VALUES($1,$2,$3,$4,1,$5,$6)`, uuid.New(), date, uuid.New(), uuid.New(), run, due)
	// Even a bound attempt plus daily receipt cannot commit without an actual inbox target.
	directory := DigestRequestID(date, "directory")
	snapshot := uuid.New()
	recipient := uuid.New()
	target := DigestTargetID(date, recipient)
	if _, err := tx.Exec(ctx, `INSERT INTO digest_requests(batch_date,source_kind,request_id,snapshot_id,observed_at,observed_at_submicro,expires_at,frozen_at) VALUES($1,'directory',$2,$3,$4,0,$5,$4)`, date, directory, snapshot, due, cutoff); err != nil {
		t.Fatal(err)
	}
	if _, err := tx.Exec(ctx, `INSERT INTO digest_directory_members(batch_date,snapshot_id,recipient_id) VALUES($1,$2,$3)`, date, snapshot, recipient); err != nil {
		t.Fatal(err)
	}
	if _, err := tx.Exec(ctx, `UPDATE digest_requests SET directory_sealed=true WHERE request_id=$1`, directory); err != nil {
		t.Fatal(err)
	}
	if _, err := tx.Exec(ctx, `UPDATE digest_batches SET problem_snapshot=(SELECT snapshot_id FROM digest_requests WHERE request_id=$2),problem_count=1,quiz_count=0,directory_snapshot=$3,status='snapshots_complete' WHERE batch_date=$1`, date, request, snapshot); err != nil {
		t.Fatal(err)
	}
	if _, err := tx.Exec(ctx, `INSERT INTO digest_effect_attempts VALUES($1,$2,$3,$4,1,$5,$6)`, uuid.New(), date, recipient, target, run, due); err != nil {
		t.Fatal(err)
	}
	if _, err := tx.Exec(ctx, `INSERT INTO digest_recipients VALUES($1,$2,$3,'committed')`, date, recipient, target); err != nil {
		t.Fatal(err)
	}
	candidateReject(t, ctx, tx, `SET CONSTRAINTS ALL IMMEDIATE`)

}
