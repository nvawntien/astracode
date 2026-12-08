package postgres

import (
	"context"
	"fmt"
	"math"
	"sync"
	"testing"
	"time"

	"github.com/google/uuid"
	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgxpool"
	"go-judge-system/services/notification/internal/domain/auth"
	"go-judge-system/services/notification/internal/domain/entity"
)

func TestInboxSnapshotConsistency(t *testing.T) {
	ctx, pool := invariantPool(t, false)

	t.Run("missing_recipient_state_returns_version_zero_without_write", func(t *testing.T) {
		userID := uuid.New()
		actor := auth.Actor{
			UserID:         userID,
			Role:           auth.User,
			SessionIAT:     100,
			SessionEXP:     1000,
			TrustedIngress: true,
		}
		store := NewInboxStore(pool)

		snap, err := store.ListOwned(ctx, actor, 1, 20)
		if err != nil {
			t.Fatalf("ListOwned err: %v", err)
		}
		if len(snap.Items) != 0 || snap.Total != 0 || snap.UnreadCount != 0 || snap.Version != 0 {
			t.Fatalf("unexpected empty snapshot: %+v", snap)
		}
		countSnap, err := store.CountUnread(ctx, actor)
		if err != nil {
			t.Fatalf("CountUnread err: %v", err)
		}
		if countSnap.UnreadCount != 0 || countSnap.Version != 0 {
			t.Fatalf("unexpected count snapshot: %+v", countSnap)
		}

		var rows int
		if err := pool.QueryRow(ctx, `SELECT count(*) FROM recipient_state WHERE recipient_id=$1`, userID.String()).Scan(&rows); err != nil {
			t.Fatalf("count recipient_state: %v", err)
		}
		if rows != 0 {
			t.Fatalf("GET created %d recipient_state row(s), want 0", rows)
		}
	})

	t.Run("ordering_digest_visibility_and_maxint64_values", func(t *testing.T) {
		userID := uuid.New()
		otherUserID := uuid.New()
		seedRecipientState(ctx, t, pool, userID, math.MaxInt64)
		seedRecipientState(ctx, t, pool, otherUserID, 1)

		tiedTime := time.Date(2026, 12, 6, 10, 0, 0, 0, time.UTC)
		olderTime := tiedTime.Add(-time.Minute)
		lowID := uuid.MustParse("00000000-0000-4000-8000-000000000001")
		highID := uuid.MustParse("ffffffff-ffff-4fff-8fff-ffffffffffff")
		olderID := uuid.New()
		digestID := uuid.New()
		foreignID := uuid.New()

		seedModerationItem(ctx, t, pool, userID, lowID, tiedTime, "9223372036854775807", nil)
		seedModerationItem(ctx, t, pool, userID, highID, tiedTime, "42", &tiedTime)
		seedModerationItem(ctx, t, pool, userID, olderID, olderTime, "7", nil)
		seedDigestItem(ctx, t, pool, userID, digestID, tiedTime.Add(time.Minute), time.Date(2026, 12, 6, 0, 0, 0, 0, time.UTC))
		seedModerationItem(ctx, t, pool, otherUserID, foreignID, tiedTime.Add(2*time.Minute), "999", nil)

		store := NewInboxStore(pool)
		userActor := auth.Actor{UserID: userID, Role: auth.User, SessionIAT: 100, SessionEXP: 1000, TrustedIngress: true}
		userSnap, err := store.ListOwned(ctx, userActor, 1, 10)
		if err != nil {
			t.Fatalf("ListOwned user err: %v", err)
		}
		if userSnap.Version != math.MaxInt64 || userSnap.Total != 3 || userSnap.UnreadCount != 2 || len(userSnap.Items) != 3 {
			t.Fatalf("unexpected user snapshot: %+v", userSnap)
		}
		if userSnap.Items[0].ID != highID || userSnap.Items[1].ID != lowID || userSnap.Items[2].ID != olderID {
			t.Fatalf("unexpected tie-broken order: got [%s, %s, %s]", userSnap.Items[0].ID, userSnap.Items[1].ID, userSnap.Items[2].ID)
		}
		if userSnap.Items[1].Reference.Subject != "9223372036854775807" {
			t.Fatalf("lost precision on subject >2^53: %q", userSnap.Items[1].Reference.Subject)
		}

		modActor := userActor
		modActor.Role = auth.Moderator
		modSnap, err := store.ListOwned(ctx, modActor, 1, 10)
		if err != nil {
			t.Fatalf("ListOwned moderator err: %v", err)
		}
		if modSnap.Total != 4 || modSnap.UnreadCount != 3 || len(modSnap.Items) != 4 || modSnap.Items[0].ID != digestID {
			t.Fatalf("unexpected moderator snapshot: %+v", modSnap)
		}
	})

	t.Run("repeatable_read_blocks_concurrent_insert_and_read_skew", func(t *testing.T) {
		userID := uuid.New()
		seedRecipientState(ctx, t, pool, userID, 1)
		firstID := uuid.New()
		t0 := time.Date(2026, 12, 6, 12, 0, 0, 0, time.UTC)
		seedModerationItem(ctx, t, pool, userID, firstID, t0, "101", nil)

		snapshotStarted := make(chan struct{})
		writerDone := make(chan struct{})
		store := &InboxStore{
			Pool: pool,
			beginTx: func(ctx context.Context, opts pgx.TxOptions) (readTx, error) {
				tx, err := pool.BeginTx(ctx, opts)
				if err != nil {
					return nil, err
				}
				return &pausingReadTx{
					Tx: tx,
					onSecondQuery: func() {
						close(snapshotStarted)
						<-writerDone
					},
				}, nil
			},
		}

		actor := auth.Actor{UserID: userID, Role: auth.User, SessionIAT: 100, SessionEXP: 1000, TrustedIngress: true}
		var snap entity.Snapshot
		var listErr error
		var wg sync.WaitGroup
		wg.Add(1)
		go func() {
			defer wg.Done()
			snap, listErr = store.ListOwned(ctx, actor, 1, 20)
		}()

		<-snapshotStarted
		secondID := uuid.New()
		seedModerationItem(ctx, t, pool, userID, secondID, t0.Add(time.Second), "102", nil)
		tx, err := pool.Begin(ctx)
		if err != nil {
			t.Fatal(err)
		}
		if _, err := tx.Exec(ctx, `UPDATE inbox_items SET read_at=$1 WHERE id=$2`, t0.Add(2*time.Second), firstID.String()); err != nil {
			_ = tx.Rollback(ctx)
			t.Fatal(err)
		}
		if _, err := tx.Exec(ctx, `UPDATE recipient_state SET version=version+2 WHERE recipient_id=$1`, userID.String()); err != nil {
			_ = tx.Rollback(ctx)
			t.Fatal(err)
		}
		if err := tx.Commit(ctx); err != nil {
			t.Fatal(err)
		}
		close(writerDone)
		wg.Wait()

		if listErr != nil {
			t.Fatalf("ListOwned err: %v", listErr)
		}
		if snap.Version != 1 || snap.Total != 1 || snap.UnreadCount != 1 || len(snap.Items) != 1 || snap.Items[0].ID != firstID {
			t.Fatalf("snapshot mixed concurrent writes: %+v", snap)
		}

		afterSnap, err := NewInboxStore(pool).ListOwned(ctx, actor, 1, 20)
		if err != nil {
			t.Fatalf("post-commit ListOwned err: %v", err)
		}
		if afterSnap.Version != 3 || afterSnap.Total != 2 || afterSnap.UnreadCount != 1 {
			t.Fatalf("unexpected post-commit snapshot: %+v", afterSnap)
		}
	})
}

type pausingReadTx struct {
	pgx.Tx
	calls         int
	onSecondQuery func()
}

func (p *pausingReadTx) QueryRow(ctx context.Context, sql string, args ...any) pgx.Row {
	p.calls++
	if p.calls == 2 && p.onSecondQuery != nil {
		p.onSecondQuery()
	}
	return p.Tx.QueryRow(ctx, sql, args...)
}

func seedRecipientState(ctx context.Context, t *testing.T, pool *pgxpool.Pool, userID uuid.UUID, version int64) {
	t.Helper()
	if _, err := pool.Exec(ctx, `INSERT INTO recipient_state(recipient_id,version) VALUES($1,$2)`, userID.String(), version); err != nil {
		t.Fatalf("seed recipient_state: %v", err)
	}
}

func seedModerationItem(ctx context.Context, t *testing.T, pool *pgxpool.Pool, userID, inboxID uuid.UUID, createdAt time.Time, subject string, readAt *time.Time) {
	t.Helper()
	tx, err := pool.Begin(ctx)
	if err != nil {
		t.Fatal(err)
	}
	defer rollback(tx)

	eventID := uuid.New()
	if _, err := tx.Exec(ctx, `INSERT INTO event_receipts(source,event_id,event_type,subject,known_digest,occurred_at,received_at) VALUES('astracode/problem-service',$1,'astracode.problem.moderation-decided.v1',$2,$3,$4,$4)`, eventID.String(), subject, make([]byte, 32), createdAt); err != nil {
		t.Fatalf("seed event_receipts: %v", err)
	}
	if _, err := tx.Exec(ctx, `INSERT INTO effect_receipts(source,event_id,recipient_id,effect_kind,target_id) VALUES('astracode/problem-service',$1,$2,'in_app',$3)`, eventID.String(), userID.String(), inboxID.String()); err != nil {
		t.Fatalf("seed effect_receipts: %v", err)
	}
	if _, err := tx.Exec(ctx, `INSERT INTO inbox_items(id,recipient_id,kind,effect_key,occurred_at,created_at,read_at,source,event_id,fact_recipient,effect_kind,content_kind,content_id,review_id,decision_id,reason_category) VALUES($1,$2,'moderation_rejected',$3,$4,$4,$5,'astracode/problem-service',$6,$2,'in_app','problem',$7,$8,$9,'quality')`, inboxID.String(), userID.String(), fmt.Sprintf("fact:%s:%s", eventID.String(), inboxID.String()), createdAt, readAt, eventID.String(), subject, uuid.New().String(), uuid.New().String()); err != nil {
		t.Fatalf("seed moderation inbox_items: %v", err)
	}
	if err := tx.Commit(ctx); err != nil {
		t.Fatalf("commit moderation seed: %v", err)
	}
}

func seedDigestItem(ctx context.Context, t *testing.T, pool *pgxpool.Pool, userID, inboxID uuid.UUID, createdAt time.Time, batchDate time.Time) {
	t.Helper()
	tx, err := pool.Begin(ctx)
	if err != nil {
		t.Fatal(err)
	}
	defer rollback(tx)

	dueAt := time.Date(batchDate.Year(), batchDate.Month(), batchDate.Day(), 2, 0, 0, 0, time.UTC)
	cutoffAt := dueAt.Add(15 * time.Minute)
	if _, err := tx.Exec(ctx, `INSERT INTO digest_batches(batch_date,due_at,cutoff_at,problem_snapshot,directory_snapshot,problem_count,quiz_count,status) VALUES($1,$2,$3,$4,$5,1,0,'snapshots_complete') ON CONFLICT DO NOTHING`, batchDate, dueAt, cutoffAt, uuid.New().String(), uuid.New().String()); err != nil {
		t.Fatalf("seed digest_batches: %v", err)
	}
	if _, err := tx.Exec(ctx, `INSERT INTO digest_recipients(batch_date,recipient_id,inbox_id,status) VALUES($1,$2,$3,'committed')`, batchDate, userID.String(), inboxID.String()); err != nil {
		t.Fatalf("seed digest_recipients: %v", err)
	}
	if _, err := tx.Exec(ctx, `INSERT INTO inbox_items(id,recipient_id,kind,effect_key,occurred_at,created_at,batch_date,digest_recipient,problem_count,quiz_count) VALUES($1,$2,'moderator_digest',$3,$4,$4,$5,$2,1,0)`, inboxID.String(), userID.String(), fmt.Sprintf("digest:%s:%s", batchDate.Format("2006-01-02"), userID.String()), createdAt, batchDate); err != nil {
		t.Fatalf("seed digest inbox_items: %v", err)
	}
	if err := tx.Commit(ctx); err != nil {
		t.Fatalf("commit digest seed: %v", err)
	}
}
