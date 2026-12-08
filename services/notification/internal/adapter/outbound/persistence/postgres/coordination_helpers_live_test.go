package postgres

// Actual helper/commit tests; only the existing supervisor's separately authorized candidate slice may enroll.
import (
	"context"
	"crypto/sha256"
	"encoding/hex"
	"errors"
	"os"
	"path/filepath"
	"runtime"
	"strings"
	"sync"
	"testing"
	"time"

	"github.com/google/uuid"
	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgxpool"
	"go-judge-system/services/notification/internal/domain"
	"go-judge-system/services/notification/internal/domain/entity"
)

func candidateArtifact(t *testing.T, name string) string {
	t.Helper()
	// The supervisor executes the compiled test binary from the repository root;
	// go test normally runs it from this package. Resolve against the compiled
	// source location, never the caller's working directory.
	_, source, _, ok := runtime.Caller(0)
	if !ok || !filepath.IsAbs(source) {
		t.Fatal("candidate fixture requires an absolute compiled source path")
	}
	data, err := os.ReadFile(filepath.Join(filepath.Dir(source), "..", "..", "..", "..", "..", "..", "..", "openspec", "changes", "add-moderation-notifications", "contracts", name))
	if err != nil {
		t.Fatal(err)
	}
	return string(data)
}

type candidateClock struct {
	mu  sync.Mutex
	now time.Time
}

func (c *candidateClock) set(now time.Time) { c.mu.Lock(); defer c.mu.Unlock(); c.now = now }
func (c *candidateClock) timing() digestTiming {
	return digestTiming{
		now: func(context.Context, pgx.Tx) (time.Time, error) { c.mu.Lock(); defer c.mu.Unlock(); return c.now, nil },
		bound: func(ctx context.Context, _ time.Time) (context.Context, context.CancelFunc) {
			return context.WithCancel(ctx)
		},
	}
}
func candidateAcquire(t *testing.T, ctx context.Context, pool *pgxpool.Pool, date string, clock *candidateClock) *DigestSession {
	t.Helper()
	session, err := acquireDigestSession(ctx, pool, date, clock.timing())
	if err != nil {
		t.Fatal(err)
	}
	return session
}
func mustSQL(t *testing.T, ctx context.Context, pool *pgxpool.Pool, sql string, args ...any) {
	t.Helper()
	if _, err := pool.Exec(ctx, sql, args...); err != nil {
		t.Fatal(err)
	}
}

// TCP Close returning does not prove the PostgreSQL backend has processed Terminate yet.
// Observe lock release before the next single acquisition/recovery assertion; never retry a fixture.
func candidateClose(t *testing.T, ctx context.Context, owner *pgxpool.Pool, session *DigestSession) {
	t.Helper()
	if err := session.Close(); err != nil {
		t.Fatal(err)
	}
	waitCtx, cancel := context.WithTimeout(ctx, 3*time.Second)
	defer cancel()
	ticker := time.NewTicker(10 * time.Millisecond)
	defer ticker.Stop()
	for {
		var released bool
		if err := owner.QueryRow(waitCtx, `SELECT NOT EXISTS(SELECT 1 FROM pg_locks WHERE locktype='advisory' AND classid=$1::oid AND objid=$2::oid AND objsubid=2 AND granted)`, digestLockNamespace, session.lockDay).Scan(&released); err != nil {
			t.Fatal(err)
		}
		if released {
			return
		}
		select {
		case <-waitCtx.Done():
			t.Fatal("old database session still owns digest lock")
		case <-ticker.C:
		}
	}
}

// The writer is a SQL-only fixture, not a member business implementation. It tests central transaction ownership.
type candidateInboxWriter struct {
	failAfterInsert bool
	changeVersion   bool
	skipInsert      bool
}

func (w candidateInboxWriter) InsertDigestSQL(ctx context.Context, tx pgx.Tx, date string, recipient, target uuid.UUID, p, q int64) error {
	if w.skipInsert {
		return nil
	}
	_, err := tx.Exec(ctx, `INSERT INTO inbox_items(id,recipient_id,kind,effect_key,occurred_at,created_at,batch_date,digest_recipient,problem_count,quiz_count)
 VALUES($1,$2,'moderator_digest',$3,clock_timestamp(),clock_timestamp(),$4,$2,$5,$6)`, target, recipient, "candidate-digest:"+target.String(), date, p, q)
	if err != nil {
		return err
	}
	if w.changeVersion {
		if _, err = tx.Exec(ctx, `UPDATE recipient_state SET version=version+1 WHERE recipient_id=$1`, recipient); err != nil {
			return err
		}
	}
	if w.failAfterInsert {
		return domain.ErrUnavailable
	}
	return nil
}
func TestCoordinationCandidateHelpersSQL(t *testing.T) {
	if os.Getenv("NOTIFICATION_CANDIDATE_SQL") != "1" {
		t.Skip("separate candidate SQL source review/resource window required")
	}
	ctx, owner := invariantPool(t, true)
	_, runtime := invariantPool(t, false)
	// Unlike the constraint-only tests, this overlay and every helper result really COMMIT in a disposable DB.
	up := strings.Split(strings.Split(candidateArtifact(t, "00003_digest_coordination.sql"), "-- +goose Up")[1], "-- +goose Down")[0]
	mustSQL(t, ctx, owner, up)
	grants := strings.ReplaceAll(candidateArtifact(t, "coordination-runtime-grants.sql"), `:"runtime"`, pgx.Identifier{"notification_app"}.Sanitize())
	mustSQL(t, ctx, owner, grants)
	t.Run("position_serialization_and_conflict_helper", func(t *testing.T) { testCandidatePosition(t, ctx, owner, runtime) })
	date := "2026-12-08"
	due, cutoff, _, _ := digestWindow(date)
	clock := &candidateClock{now: due.Add(time.Minute)}
	session := candidateAcquire(t, ctx, runtime, date, clock)
	defer func() { _ = session.Close() }()
	var counts, directory DigestEvidence
	var members = []uuid.UUID{uuid.New(), uuid.New(), uuid.New()}
	t.Run("committed_request_and_retry_reservation", func(t *testing.T) {
		id, err := session.PrepareRequest(ctx, "counts")
		if err != nil {
			t.Fatal(err)
		}
		var persisted uuid.UUID
		if err = owner.QueryRow(ctx, `SELECT request_id FROM digest_requests WHERE batch_date=$1 AND source_kind='counts'`, date).Scan(&persisted); err != nil || persisted != id {
			t.Fatal("request was not committed before I/O", err)
		}
		call, err := session.ReserveCall(ctx, "counts", "")
		if err != nil || call.Ordinal != 1 || call.RequestID != id {
			t.Fatal(call, err)
		}
		var calls int
		if err = owner.QueryRow(ctx, `SELECT calls FROM digest_rpc_operations WHERE request_id=$1`, id).Scan(&calls); err != nil || calls != 1 {
			t.Fatal("reservation not committed", err)
		}
		// Simulate lost successful RPC response: do not freeze; close controller and recover the SAME request.
		_, oldGen, _ := session.Binding()
		candidateClose(t, ctx, owner, session)
		session = candidateAcquire(t, ctx, runtime, date, clock)
		_, nextGen, _ := session.Binding()
		if nextGen != oldGen+1 {
			t.Fatal("takeover did not fence generation")
		}
		recovered, err := session.PrepareRequest(ctx, "counts")
		if err != nil || recovered != id {
			t.Fatal("replacement request allocated", err)
		}
		call, err = session.ReserveCall(ctx, "counts", "")
		if err != nil || call.Ordinal != 2 {
			t.Fatal("restart reset consumed retry budget", err)
		}
		counts = DigestEvidence{RequestID: id, SnapshotID: uuid.New(), ObservedAt: due.Add(123456789 * time.Nanosecond), ExpiresAt: cutoff, Problems: 2, Quizzes: 1}
		if err = session.FreezeEvidence(ctx, "counts", counts, true, nil); err != nil {
			t.Fatal(err)
		}
	})
	t.Run("complete_population_is_committed_and_cannot_grow", func(t *testing.T) {
		id, err := session.PrepareRequest(ctx, "directory")
		if err != nil {
			t.Fatal(err)
		}
		if _, err = session.ReserveCall(ctx, "directory", ""); err != nil {
			t.Fatal(err)
		}
		directory = DigestEvidence{RequestID: id, SnapshotID: uuid.New(), ObservedAt: due.Add(987654321 * time.Nanosecond), ExpiresAt: cutoff}
		if err = session.FreezeEvidence(ctx, "directory", directory, true, members); err != nil {
			t.Fatal(err)
		}
		var count int
		var sealed bool
		if err = owner.QueryRow(ctx, `SELECT directory_sealed FROM digest_requests WHERE request_id=$1`, id).Scan(&sealed); err != nil || !sealed {
			t.Fatal("directory not sealed", err)
		}
		if err = owner.QueryRow(ctx, `SELECT count(*) FROM digest_directory_members WHERE batch_date=$1`, date).Scan(&count); err != nil || count != len(members) {
			t.Fatal("partial/uncommitted population", err)
		}
		_, err = runtime.Exec(ctx, `INSERT INTO digest_directory_members(batch_date,snapshot_id,recipient_id) VALUES($1,$2,$3)`, date, directory.SnapshotID, uuid.New())
		expectSQL(t, err, "23514")
		_, err = runtime.Exec(ctx, `UPDATE digest_directory_members SET recipient_id=$2 WHERE batch_date=$1`, date, uuid.New())
		expectSQL(t, err, "42501")
		_, err = runtime.Exec(ctx, `UPDATE digest_requests SET directory_sealed=false WHERE request_id=$1`, id)
		expectSQL(t, err, "23514")
		// Sealing is also mandatory at COMMIT: a nonzero snapshot cannot publish an unsealed population.
		otherDate := "2026-12-09"
		od, oc, _, _ := digestWindow(otherDate)
		tx, err := owner.Begin(ctx)
		if err != nil {
			t.Fatal(err)
		}
		if _, err = tx.Exec(ctx, `INSERT INTO digest_batches(batch_date,due_at,cutoff_at,status) VALUES($1,$2,$3,'pending')`, otherDate, od, oc); err != nil {
			t.Fatal(err)
		}
		if _, err = tx.Exec(ctx, `INSERT INTO digest_requests(batch_date,source_kind,request_id,snapshot_id,observed_at,observed_at_submicro,expires_at,frozen_at) VALUES($1,'directory',$2,$3,$4,0,$5,$4)`, otherDate, DigestRequestID(otherDate, "directory"), uuid.New(), od, oc); err != nil {
			t.Fatal(err)
		}
		expectSQL(t, tx.Commit(ctx), "23514")
	})
	t.Run("lossless_native_snapshot_replay_and_recovery", func(t *testing.T) {
		for _, source := range []struct {
			kind     string
			evidence DigestEvidence
			members  []uuid.UUID
		}{{"counts", counts, nil}, {"directory", directory, members}} {
			if err := session.FreezeEvidence(ctx, source.kind, source.evidence, true, source.members); err != nil {
				t.Fatal("same native snapshot is not idempotent", err)
			}
			got, exists, err := ReadFrozenDigestEvidence(ctx, runtime, date, source.kind)
			if err != nil || !exists || got.RequestID != source.evidence.RequestID || got.SnapshotID != source.evidence.SnapshotID || !got.ObservedAt.Equal(source.evidence.ObservedAt) || !got.ExpiresAt.Equal(source.evidence.ExpiresAt) || got.Problems != source.evidence.Problems || got.Quizzes != source.evidence.Quizzes {
				t.Fatal("native snapshot changed across committed recovery", err)
			}
			conflict := source.evidence
			conflict.ObservedAt = conflict.ObservedAt.Add(time.Nanosecond)
			if err := session.FreezeEvidence(ctx, source.kind, conflict, true, source.members); !errors.Is(err, domain.ErrConflict) {
				t.Fatal("distinct nanosecond evidence silently merged", err)
			}
			_, err = runtime.Exec(ctx, `UPDATE digest_requests SET observed_at_submicro=NULL WHERE request_id=$1`, source.evidence.RequestID)
			expectSQL(t, err, "23514")
		}
	})
	t.Run("generation_takeover_and_frozen_population_recovery", func(t *testing.T) {
		stale := session
		_, previous, _ := stale.Binding()
		candidateClose(t, ctx, owner, stale)
		session = candidateAcquire(t, ctx, runtime, date, clock)
		_, generation, _ := session.Binding()
		contender, contendErr := acquireDigestSession(ctx, runtime, date, clock.timing())
		if contender != nil {
			_ = contender.Close()
			t.Fatal("two digest owners acquired same date")
		}
		if !errors.Is(contendErr, domain.ErrStaleFence) {
			t.Fatal(contendErr)
		}
		session.mu.Lock()
		session.generation = previous
		session.mu.Unlock()
		if _, err := session.PrepareRequest(ctx, "counts"); !errors.Is(err, domain.ErrStaleFence) {
			t.Fatal("persisted generation fence bypassed", err)
		}
		session.mu.Lock()
		session.generation = generation
		session.mu.Unlock()
		if generation != previous+1 {
			t.Fatal("generation not monotonic")
		}
		if _, err := stale.PrepareRequest(ctx, "counts"); !errors.Is(err, domain.ErrStaleFence) {
			t.Fatal("stale controller mutated storage", err)
		}
		for _, source := range []struct {
			kind     string
			evidence DigestEvidence
			members  []uuid.UUID
		}{{"counts", counts, nil}, {"directory", directory, members}} {
			recovered, list, ok, err := session.LoadEvidence(ctx, source.kind)
			if err != nil || !ok || recovered.RequestID != source.evidence.RequestID || recovered.SnapshotID != source.evidence.SnapshotID || !recovered.ObservedAt.Equal(source.evidence.ObservedAt) || !recovered.ExpiresAt.Equal(source.evidence.ExpiresAt) || recovered.Problems != source.evidence.Problems || recovered.Quizzes != source.evidence.Quizzes || len(list) != len(source.members) {
				t.Fatal("generation takeover lost exact native evidence or frozen population", err)
			}
			if err = session.FreezeEvidence(ctx, source.kind, recovered, true, list); err != nil {
				t.Fatal("replay of recovered nanosecond evidence not idempotent", err)
			}
			conflict := recovered
			conflict.ObservedAt = conflict.ObservedAt.Add(time.Nanosecond)
			if err = session.FreezeEvidence(ctx, source.kind, conflict, true, list); !errors.Is(err, domain.ErrConflict) {
				t.Fatal("recovery silently merged distinct nanosecond evidence", err)
			}
			again, _, found, loadErr := session.LoadEvidence(ctx, source.kind)
			if loadErr != nil || !found || !again.ObservedAt.Equal(source.evidence.ObservedAt) {
				t.Fatal("conflicting replay changed the original observation", loadErr)
			}
			if source.kind == "directory" {
				if err = session.FreezeEvidence(ctx, source.kind, recovered, true, append(list, uuid.New())); !errors.Is(err, domain.ErrConflict) {
					t.Fatal("population replacement accepted", err)
				}
			}
		}
	})
	t.Run("recipient_atomicity_and_primary_recovery", func(t *testing.T) {
		recipient := members[0]
		if _, err := session.CommitRecipient(ctx, recipient, candidateInboxWriter{failAfterInsert: true}); !errors.Is(err, domain.ErrUnavailable) {
			t.Fatal(err)
		}
		var rows int
		if err := owner.QueryRow(ctx, `SELECT (SELECT count(*) FROM digest_recipients WHERE recipient_id=$1)+(SELECT count(*) FROM inbox_items WHERE recipient_id=$1)+(SELECT count(*) FROM digest_effect_attempts WHERE recipient_id=$1)+(SELECT count(*) FROM recipient_state WHERE recipient_id=$1)`, recipient).Scan(&rows); err != nil || rows != 0 {
			t.Fatal("partial recipient transaction escaped rollback", err)
		}
		if _, err := session.CommitRecipient(ctx, recipient, candidateInboxWriter{skipInsert: true}); !errors.Is(err, domain.ErrConflict) {
			t.Fatal("receipt without inbox accepted", err)
		}
		if _, err := session.CommitRecipient(ctx, recipient, candidateInboxWriter{changeVersion: true}); !errors.Is(err, domain.ErrConflict) {
			t.Fatal("double version writer accepted", err)
		}
		simultaneous := make(chan error, 2)
		for i := 0; i < 2; i++ {
			go func() { _, err := session.CommitRecipient(ctx, recipient, candidateInboxWriter{}); simultaneous <- err }()
		}
		for i := 0; i < 2; i++ {
			if err := <-simultaneous; err != nil {
				t.Fatal("concurrent commit", err)
			}
		}
		result, err := session.CommitRecipient(ctx, recipient, candidateInboxWriter{})
		if err != nil || !result.Exists {
			t.Fatal(result, err)
		}
		// Discard the returned result (lost application reply) and reconcile on a different connection after Close.
		if _, err := ResolveDigestRecipient(ctx, runtime, date, recipient); !errors.Is(err, domain.ErrUnavailable) {
			t.Fatal("active predecessor was treated as resolved", err)
		}
		candidateClose(t, ctx, owner, session)
		recovered, err := ResolveDigestRecipient(ctx, runtime, date, recipient)
		if err != nil || !recovered.Exists || recovered.TargetID != DigestTargetID(date, recipient) || recovered.ObservedAt.IsZero() {
			t.Fatal("primary recovery failed", err)
		}
		var version int64
		if err = owner.QueryRow(ctx, `SELECT version FROM recipient_state WHERE recipient_id=$1`, recipient).Scan(&version); err != nil || version != 1 {
			t.Fatal("effect/version not unique", err)
		}
		session = candidateAcquire(t, ctx, runtime, date, clock)
		if _, err = session.CommitRecipient(ctx, recipient, candidateInboxWriter{}); err != nil {
			t.Fatal("replay failed", err)
		}
		if err = owner.QueryRow(ctx, `SELECT version FROM recipient_state WHERE recipient_id=$1`, recipient).Scan(&version); err != nil || version != 1 {
			t.Fatal("duplicate increment", err)
		}
		// No post-cutoff new attempt; committed state remains recoverable even when the caller clock is past cutoff.
		clock.set(cutoff)
		if _, err = session.CommitRecipient(ctx, members[1], candidateInboxWriter{}); !errors.Is(err, domain.ErrDeadline) {
			t.Fatal("post-cutoff effect admitted", err)
		}
		candidateClose(t, ctx, owner, session)
		if recovered, err = ResolveDigestRecipient(ctx, runtime, date, recipient); err != nil || !recovered.Exists {
			t.Fatal("actual committed effect lost after cutoff", err)
		}
		if missing, err := ResolveDigestRecipient(ctx, runtime, date, members[1]); err != nil || missing.Exists {
			t.Fatal("recovery fabricated a replacement", err)
		}
	})
}
func testCandidatePosition(t *testing.T, ctx context.Context, owner, runtime *pgxpool.Pool) {
	store := ConflictHoldingStore{Store: &Store{Pool: runtime}}
	fact := entity.Fact{Source: "fixture/problem", ID: uuid.New(), Type: "fixture.moderation.v1", Subject: "fixture/1", Digest: sha256.Sum256([]byte("accepted")), OccurredAt: time.Unix(1, 0)}
	d := entity.Disposition{Position: entity.Position{Topic: "fixture.problem.events", Partition: 0, Offset: 1}, Digest: sha256.Sum256([]byte("raw1")), Category: "completed", SeenAt: time.Unix(2, 0)}
	if _, err := store.ApplyFactOnce(ctx, fact, nil, d); err != nil {
		t.Fatal(err)
	}
	conflict := fact
	conflict.Digest = sha256.Sum256([]byte("conflicting"))
	d.Position.Offset = 2
	d.Digest = sha256.Sum256([]byte("raw2"))
	if _, err := store.ApplyFactOnce(ctx, conflict, nil, d); !errors.Is(err, domain.ErrConflict) {
		t.Fatal("conflict was acknowledged", err)
	}
	var count int
	if err := owner.QueryRow(ctx, `SELECT count(*) FROM event_conflict_incidents WHERE offset_value=2`).Scan(&count); err != nil || count != 1 {
		t.Fatal("incident not committed", err)
	}
	var original []byte
	if err := owner.QueryRow(ctx, `SELECT known_digest FROM event_receipts WHERE source=$1 AND event_id=$2`, fact.Source, fact.ID).Scan(&original); err != nil || string(original) != string(fact.Digest[:]) {
		t.Fatal("accepted fact overwritten", err)
	}
	// Hold an incident transaction open. The actual disposition helper MUST wait on the same position row.
	tx, err := owner.Begin(ctx)
	if err != nil {
		t.Fatal(err)
	}
	defer rollback(tx)
	pos := entity.Position{Topic: d.Position.Topic, Partition: 0, Offset: 3}
	if err = lockCandidatePosition(ctx, tx, pos); err != nil {
		t.Fatal(err)
	}
	if _, err = tx.Exec(ctx, `INSERT INTO event_conflict_incidents VALUES($1,0,3,$2,$3,$4,clock_timestamp())`, pos.Topic, d.Digest[:], fact.Digest[:], conflict.Digest[:]); err != nil {
		t.Fatal(err)
	}
	waiting := make(chan error, 1)
	go func() {
		waiting <- store.RecordDisposition(ctx, entity.Disposition{Position: pos, Digest: d.Digest, Category: "unsupported", SeenAt: d.SeenAt})
	}()
	waitCtx, cancel := context.WithTimeout(ctx, 3*time.Second)
	defer cancel()
	ticker := time.NewTicker(10 * time.Millisecond)
	defer ticker.Stop()
	for {
		var blocked int
		if err = owner.QueryRow(waitCtx, `SELECT count(*) FROM pg_stat_activity WHERE usename='notification_app' AND wait_event_type='Lock' AND query LIKE '%notification_lock_position%'`).Scan(&blocked); err != nil {
			t.Fatal(err)
		}
		if blocked > 0 {
			break
		}
		select {
		case err = <-waiting:
			t.Fatalf("disposition escaped position lock: %v", err)
		case <-waitCtx.Done():
			t.Fatal("no database lock wait observed")
		case <-ticker.C:
		}
	}
	if err = tx.Commit(ctx); err != nil {
		t.Fatal(err)
	}
	select {
	case err = <-waiting:
		if !errors.Is(err, domain.ErrConflict) {
			t.Fatal("held record became a disposition", err)
		}
	case <-ctx.Done():
		t.Fatal(ctx.Err())
	}
	if err = owner.QueryRow(ctx, `SELECT count(*) FROM transport_dispositions WHERE topic=$1 AND offset_value IN (2,3)`, pos.Topic).Scan(&count); err != nil || count != 0 {
		t.Fatal("conflict advanced durable disposition", err)
	}
	// SYNTHETIC operator attestation inside the disposable fixture, not a real owner approval.
	revision := sha256.Sum256([]byte("fixture reviewed decoder artifact"))
	_, err = runtime.Exec(ctx, `INSERT INTO event_conflict_recoveries VALUES($1,0,2,$2,$3,$4,'https://github.com/nvawntien/astracode/issues/1')`, pos.Topic, revision[:], fact.Source, fact.ID)
	expectSQL(t, err, "42501")
	mustSQL(t, ctx, owner, `INSERT INTO event_conflict_recoveries VALUES($1,0,2,$2,$3,$4,'https://github.com/nvawntien/astracode/issues/1')`, pos.Topic, revision[:], fact.Source, fact.ID)
	if _, err = store.ApplyFactOnce(ctx, fact, nil, d); !errors.Is(err, domain.ErrConflict) {
		t.Fatal("attestation without pinned decoder released hold", err)
	}
	// A custom session value is user-settable, so it MUST NOT grant recovery authority.
	bypass, err := runtime.Begin(ctx)
	if err != nil {
		t.Fatal(err)
	}
	if _, err = bypass.Exec(ctx, `SELECT set_config('notification.reviewed_decoder_sha256',$1,true)`, hex.EncodeToString(revision[:])); err != nil {
		t.Fatal(err)
	}
	_, err = bypass.Exec(ctx, `INSERT INTO transport_dispositions(topic,partition,offset_value,value_digest,category,seen_at) VALUES($1,0,2,$2,'completed',clock_timestamp())`, pos.Topic, d.Digest[:])
	expectSQL(t, err, "23514")
	rollback(bypass)
	store.DecoderRevision = revision
	if _, err = store.ApplyFactOnce(ctx, fact, nil, d); !errors.Is(err, domain.ErrConflict) {
		t.Fatal("ordinary runtime impersonated maintenance authority", err)
	}
	maintenance := ConflictHoldingStore{Store: &Store{Pool: owner}, DecoderRevision: revision}
	if _, err = maintenance.ApplyFactOnce(ctx, conflict, nil, d); !errors.Is(err, domain.ErrConflict) {
		t.Fatal("genuine identity collision bypassed by owning maintenance", err)
	}
	repaired, err := maintenance.ApplyFactOnce(ctx, fact, nil, d)
	if err != nil || !repaired.Existing {
		t.Fatal("reviewed decoder did not recover original fact", err)
	}
	if err = store.RecordDisposition(ctx, entity.Disposition{Position: d.Position, Digest: d.Digest, Category: "unsupported", SeenAt: d.SeenAt}); !errors.Is(err, domain.ErrConflict) {
		t.Fatal("repair enabled non-fact skip", err)
	}
	if err = owner.QueryRow(ctx, `SELECT count(*) FROM event_conflict_incidents WHERE topic=$1 AND offset_value=2`, pos.Topic).Scan(&count); err != nil || count != 1 {
		t.Fatal("repair erased incident", err)
	}
}

// No database or fixture enrollment: verify artifact access from an unrelated cwd.
func TestCandidateArtifactWorkingDirectory(t *testing.T) {
	t.Chdir(t.TempDir())
	for _, name := range []string{"00003_digest_coordination.sql", "coordination-runtime-grants.sql"} {
		if text := candidateArtifact(t, name); strings.TrimSpace(text) == "" {
			t.Fatalf("empty candidate artifact: %s", name)
		}
	}
}
