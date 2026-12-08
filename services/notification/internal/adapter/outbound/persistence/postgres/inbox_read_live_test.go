package postgres

import (
	"context"
	"errors"
	"sync"
	"testing"
	"time"

	"github.com/google/uuid"
	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgtype"
	"go-judge-system/services/notification/internal/domain"
	"go-judge-system/services/notification/internal/domain/auth"
	"go-judge-system/services/notification/internal/domain/entity"
)

func TestReadRetryAfterMutation(t *testing.T) {
	ctx, pool := invariantPool(t, false)

	t.Run("first_and_repeated_read_retains_first_timestamp_and_single_version_bump", func(t *testing.T) {
		userID := uuid.New()
		seedRecipientState(ctx, t, pool, userID, 1)
		item1 := uuid.New()
		item2 := uuid.New()
		t0 := time.Date(2026, 12, 8, 8, 0, 0, 0, time.UTC)
		seedModerationItem(ctx, t, pool, userID, item1, t0, "1001", nil)
		seedModerationItem(ctx, t, pool, userID, item2, t0.Add(time.Second), "1002", nil)

		actor := auth.Actor{UserID: userID, Role: auth.User, SessionIAT: 100, SessionEXP: 1000, TrustedIngress: true}
		store := NewInboxStore(pool)

		first, err := store.MarkReadOwned(ctx, actor, item1)
		if err != nil {
			t.Fatalf("first MarkReadOwned err: %v", err)
		}
		if first.ID != item1 || first.ReadAt.IsZero() || first.Version != 2 || first.UnreadCount != 1 {
			t.Fatalf("unexpected first ReadState: %+v", first)
		}

		retry, err := store.MarkReadOwned(ctx, actor, item1)
		if err != nil {
			t.Fatalf("retry MarkReadOwned err: %v", err)
		}
		if retry.ID != item1 || !retry.ReadAt.Equal(first.ReadAt) || retry.Version != 2 || retry.UnreadCount != 1 {
			t.Fatalf("unexpected retry ReadState (must preserve read_at and not bump version): %+v", retry)
		}

		var dbVersion int64
		var dbReadAt pgtype.Timestamptz
		if err := pool.QueryRow(ctx, `SELECT version FROM recipient_state WHERE recipient_id=$1`, userID.String()).Scan(&dbVersion); err != nil {
			t.Fatalf("query recipient_state: %v", err)
		}
		if err := pool.QueryRow(ctx, `SELECT read_at FROM inbox_items WHERE id=$1`, item1.String()).Scan(&dbReadAt); err != nil {
			t.Fatalf("query inbox_items: %v", err)
		}
		if dbVersion != 2 || !dbReadAt.Valid || !dbReadAt.Time.UTC().Equal(first.ReadAt) {
			t.Fatalf("unexpected DB state: version=%d read_at=%v", dbVersion, dbReadAt)
		}
	})

	t.Run("retry_after_intervening_insert_returns_newer_version_and_count_without_extra_bump", func(t *testing.T) {
		userID := uuid.New()
		seedRecipientState(ctx, t, pool, userID, 1)
		item1 := uuid.New()
		t0 := time.Date(2026, 12, 8, 9, 0, 0, 0, time.UTC)
		seedModerationItem(ctx, t, pool, userID, item1, t0, "2001", nil)

		actor := auth.Actor{UserID: userID, Role: auth.User, SessionIAT: 100, SessionEXP: 1000, TrustedIngress: true}
		store := NewInboxStore(pool)

		first, err := store.MarkReadOwned(ctx, actor, item1)
		if err != nil {
			t.Fatalf("first MarkReadOwned err: %v", err)
		}
		if first.Version != 2 || first.UnreadCount != 0 {
			t.Fatalf("unexpected first state: %+v", first)
		}

		// Intervening insert with recipient_state lock and version bump (like ApplyFactOnce).
		item2 := uuid.New()
		seedModerationItem(ctx, t, pool, userID, item2, t0.Add(time.Minute), "2002", nil)
		tx, err := pool.Begin(ctx)
		if err != nil {
			t.Fatal(err)
		}
		defer rollback(tx)
		if _, err := tx.Exec(ctx, `SELECT version FROM recipient_state WHERE recipient_id=$1 FOR UPDATE`, userID.String()); err != nil {
			t.Fatal(err)
		}
		if _, err := tx.Exec(ctx, `UPDATE recipient_state SET version=version+1 WHERE recipient_id=$1`, userID.String()); err != nil {
			t.Fatal(err)
		}
		if err := tx.Commit(ctx); err != nil {
			t.Fatal(err)
		}

		retry, err := store.MarkReadOwned(ctx, actor, item1)
		if err != nil {
			t.Fatalf("retry after insert err: %v", err)
		}
		if !retry.ReadAt.Equal(first.ReadAt) {
			t.Fatalf("first read_at mutated: got %v, want %v", retry.ReadAt, first.ReadAt)
		}
		if retry.Version != 3 || retry.UnreadCount != 1 {
			t.Fatalf("retry did not return latest coherent version/count: %+v", retry)
		}
	})

	t.Run("retry_after_other_item_read_returns_newer_version_and_lower_count_without_extra_bump", func(t *testing.T) {
		userID := uuid.New()
		seedRecipientState(ctx, t, pool, userID, 1)
		item1 := uuid.New()
		item2 := uuid.New()
		t0 := time.Date(2026, 12, 8, 9, 30, 0, 0, time.UTC)
		seedModerationItem(ctx, t, pool, userID, item1, t0, "2010", nil)
		seedModerationItem(ctx, t, pool, userID, item2, t0.Add(time.Second), "2011", nil)

		actor := auth.Actor{UserID: userID, Role: auth.User, SessionIAT: 100, SessionEXP: 1000, TrustedIngress: true}
		store := NewInboxStore(pool)

		st1, err := store.MarkReadOwned(ctx, actor, item1)
		if err != nil {
			t.Fatalf("mark item1 err: %v", err)
		}
		st2, err := store.MarkReadOwned(ctx, actor, item2)
		if err != nil {
			t.Fatalf("mark item2 err: %v", err)
		}
		if st2.Version != 3 || st2.UnreadCount != 0 {
			t.Fatalf("unexpected st2: %+v", st2)
		}

		retry1, err := store.MarkReadOwned(ctx, actor, item1)
		if err != nil {
			t.Fatalf("retry item1 err: %v", err)
		}
		if !retry1.ReadAt.Equal(st1.ReadAt) || retry1.Version != 3 || retry1.UnreadCount != 0 {
			t.Fatalf("unexpected retry1 after item2 read: %+v", retry1)
		}
	})

	t.Run("lock_wait_sees_latest_committed_state_under_read_committed", func(t *testing.T) {
		userID := uuid.New()
		seedRecipientState(ctx, t, pool, userID, 1)
		item1 := uuid.New()
		item2 := uuid.New()
		t0 := time.Date(2026, 12, 8, 10, 0, 0, 0, time.UTC)
		seedModerationItem(ctx, t, pool, userID, item1, t0, "3001", nil)

		// Hold recipient_state FOR UPDATE in blockerTx while waiterTx already began its READ COMMITTED tx.
		blockerTx, err := pool.Begin(ctx)
		if err != nil {
			t.Fatal(err)
		}
		defer rollback(blockerTx)
		var blockedVersion int64
		if err := blockerTx.QueryRow(ctx, `SELECT version FROM recipient_state WHERE recipient_id=$1 FOR UPDATE`, userID.String()).Scan(&blockedVersion); err != nil {
			t.Fatal(err)
		}

		waiterStarted := make(chan struct{})
		blockerCommitted := make(chan struct{})
		waiterStore := &InboxStore{
			Pool: pool,
			beginTx: func(ctx context.Context, opts pgx.TxOptions) (readTx, error) {
				tx, err := pool.BeginTx(ctx, opts)
				if err != nil {
					return nil, err
				}
				return &markReadPausingTx{
					Tx: tx,
					onFirstQuery: func() {
						close(waiterStarted)
						<-blockerCommitted
					},
				}, nil
			},
		}

		actor := auth.Actor{UserID: userID, Role: auth.User, SessionIAT: 100, SessionEXP: 1000, TrustedIngress: true}
		var waiterState entity.ReadState
		var waiterErr error
		var wg sync.WaitGroup
		wg.Add(1)
		go func() {
			defer wg.Done()
			waiterState, waiterErr = waiterStore.MarkReadOwned(ctx, actor, item1)
		}()

		<-waiterStarted
		// Now waiter's READ COMMITTED transaction is already open BEFORE blocker commits.
		// Blocker marks item1 read, inserts item2, bumps version by 2 (1 -> 3), and commits.
		committedReadAt := t0.Add(5 * time.Second)
		if _, err := blockerTx.Exec(ctx, `UPDATE inbox_items SET read_at=$1 WHERE id=$2`, committedReadAt, item1.String()); err != nil {
			t.Fatal(err)
		}
		eventID := uuid.New()
		if _, err := blockerTx.Exec(ctx, `INSERT INTO event_receipts(source,event_id,event_type,subject,known_digest,occurred_at,received_at) VALUES('astracode/problem-service',$1,'astracode.problem.moderation-decided.v1','3002',$2,$3,$3)`, eventID.String(), make([]byte, 32), t0.Add(time.Minute)); err != nil {
			t.Fatal(err)
		}
		if _, err := blockerTx.Exec(ctx, `INSERT INTO effect_receipts(source,event_id,recipient_id,effect_kind,target_id) VALUES('astracode/problem-service',$1,$2,'in_app',$3)`, eventID.String(), userID.String(), item2.String()); err != nil {
			t.Fatal(err)
		}
		if _, err := blockerTx.Exec(ctx, `INSERT INTO inbox_items(id,recipient_id,kind,effect_key,occurred_at,created_at,source,event_id,fact_recipient,effect_kind,content_kind,content_id,review_id,decision_id,reason_category) VALUES($1,$2,'moderation_rejected',$3,$4,$4,'astracode/problem-service',$5,$2,'in_app','problem','3002',$6,$7,'quality')`, item2.String(), userID.String(), "fact:"+eventID.String()+":"+item2.String(), t0.Add(time.Minute), eventID.String(), uuid.New().String(), uuid.New().String()); err != nil {
			t.Fatal(err)
		}
		if _, err := blockerTx.Exec(ctx, `UPDATE recipient_state SET version=version+2 WHERE recipient_id=$1`, userID.String()); err != nil {
			t.Fatal(err)
		}
		if err := blockerTx.Commit(ctx); err != nil {
			t.Fatal(err)
		}
		close(blockerCommitted)
		wg.Wait()

		if waiterErr != nil {
			t.Fatalf("waiter MarkReadOwned err: %v", waiterErr)
		}
		if !waiterState.ReadAt.Equal(committedReadAt) || waiterState.Version != 3 || waiterState.UnreadCount != 1 {
			t.Fatalf("lock-wait did not observe latest committed state: %+v", waiterState)
		}
	})

	t.Run("concurrent_same_item_reads_retain_first_read_at_and_bump_once", func(t *testing.T) {
		userID := uuid.New()
		seedRecipientState(ctx, t, pool, userID, 1)
		item1 := uuid.New()
		item2 := uuid.New()
		t0 := time.Date(2026, 12, 8, 10, 30, 0, 0, time.UTC)
		seedModerationItem(ctx, t, pool, userID, item1, t0, "4001", nil)
		seedModerationItem(ctx, t, pool, userID, item2, t0.Add(time.Second), "4002", nil)

		const workers = 8
		actor := auth.Actor{UserID: userID, Role: auth.User, SessionIAT: 100, SessionEXP: 1000, TrustedIngress: true}
		store := NewInboxStore(pool)

		start := make(chan struct{})
		results := make([]entity.ReadState, workers)
		errs := make([]error, workers)
		var wg sync.WaitGroup
		for i := 0; i < workers; i++ {
			wg.Add(1)
			go func(idx int) {
				defer wg.Done()
				<-start
				results[idx], errs[idx] = store.MarkReadOwned(ctx, actor, item1)
			}(i)
		}
		close(start)
		wg.Wait()

		for i := 0; i < workers; i++ {
			if errs[i] != nil {
				t.Fatalf("worker %d err: %v", i, errs[i])
			}
			if !results[i].ReadAt.Equal(results[0].ReadAt) {
				t.Fatalf("worker %d read_at mismatch: got %v, want %v", i, results[i].ReadAt, results[0].ReadAt)
			}
			if results[i].Version != 2 || results[i].UnreadCount != 1 {
				t.Fatalf("worker %d unexpected state: %+v", i, results[i])
			}
		}
	})

	t.Run("concurrent_different_item_reads_serialize_without_lost_increments", func(t *testing.T) {
		userID := uuid.New()
		seedRecipientState(ctx, t, pool, userID, 1)
		items := []uuid.UUID{uuid.New(), uuid.New(), uuid.New()}
		t0 := time.Date(2026, 12, 8, 11, 0, 0, 0, time.UTC)
		for i, id := range items {
			seedModerationItem(ctx, t, pool, userID, id, t0.Add(time.Duration(i)*time.Second), "5001", nil)
		}

		actor := auth.Actor{UserID: userID, Role: auth.User, SessionIAT: 100, SessionEXP: 1000, TrustedIngress: true}
		store := NewInboxStore(pool)

		start := make(chan struct{})
		states := make([]entity.ReadState, len(items))
		errs := make([]error, len(items))
		var wg sync.WaitGroup
		for i, id := range items {
			wg.Add(1)
			go func(idx int, itemID uuid.UUID) {
				defer wg.Done()
				<-start
				states[idx], errs[idx] = store.MarkReadOwned(ctx, actor, itemID)
			}(i, id)
		}
		close(start)
		wg.Wait()

		seenVersions := make(map[int64]int64, len(items))
		for i := range items {
			if errs[i] != nil {
				t.Fatalf("item %d err: %v", i, errs[i])
			}
			seenVersions[states[i].Version] = states[i].UnreadCount
		}
		if len(seenVersions) != 3 || seenVersions[2] != 2 || seenVersions[3] != 1 || seenVersions[4] != 0 {
			t.Fatalf("non-serializable version/unread pairs across concurrent reads: %v", seenVersions)
		}

		var dbVersion int64
		if err := pool.QueryRow(ctx, `SELECT version FROM recipient_state WHERE recipient_id=$1`, userID.String()).Scan(&dbVersion); err != nil {
			t.Fatal(err)
		}
		if dbVersion != 4 {
			t.Fatalf("db version = %d, want 4", dbVersion)
		}
	})

	t.Run("hidden_digest_and_foreign_staff_return_not_found_without_mutation", func(t *testing.T) {
		userID := uuid.New()
		staffID := uuid.New()
		seedRecipientState(ctx, t, pool, userID, 1)
		seedRecipientState(ctx, t, pool, staffID, 5)

		modItemID := uuid.New()
		digestID := uuid.New()
		t0 := time.Date(2026, 12, 8, 11, 30, 0, 0, time.UTC)
		seedModerationItem(ctx, t, pool, userID, modItemID, t0, "6001", nil)
		seedDigestItem(ctx, t, pool, userID, digestID, t0.Add(time.Minute), time.Date(2026, 12, 8, 0, 0, 0, 0, time.UTC))

		store := NewInboxStore(pool)
		userActor := auth.Actor{UserID: userID, Role: auth.User, SessionIAT: 100, SessionEXP: 1000, TrustedIngress: true}
		staffActor := auth.Actor{UserID: staffID, Role: auth.Admin, SessionIAT: 100, SessionEXP: 1000, TrustedIngress: true}

		if _, err := store.MarkReadOwned(ctx, userActor, digestID); !errors.Is(err, domain.ErrNotFound) {
			t.Fatalf("user on hidden digest err = %v, want domain.ErrNotFound", err)
		}
		if _, err := store.MarkReadOwned(ctx, staffActor, modItemID); !errors.Is(err, domain.ErrNotFound) {
			t.Fatalf("staff on foreign item err = %v, want domain.ErrNotFound", err)
		}

		var userVer, staffVer int64
		if err := pool.QueryRow(ctx, `SELECT version FROM recipient_state WHERE recipient_id=$1`, userID.String()).Scan(&userVer); err != nil {
			t.Fatal(err)
		}
		if err := pool.QueryRow(ctx, `SELECT version FROM recipient_state WHERE recipient_id=$1`, staffID.String()).Scan(&staffVer); err != nil {
			t.Fatal(err)
		}
		if userVer != 1 || staffVer != 5 {
			t.Fatalf("versions mutated on denied reads: user=%d staff=%d", userVer, staffVer)
		}

		// Moderator role on own digest succeeds and counts both items.
		modActor := userActor
		modActor.Role = auth.Moderator
		st, err := store.MarkReadOwned(ctx, modActor, digestID)
		if err != nil {
			t.Fatalf("moderator on own digest err: %v", err)
		}
		if st.Version != 2 || st.UnreadCount != 1 {
			t.Fatalf("unexpected moderator digest ReadState: %+v", st)
		}
	})

	t.Run("rollback_and_cancellation_leave_read_and_version_atomic", func(t *testing.T) {
		userID := uuid.New()
		seedRecipientState(ctx, t, pool, userID, 1)
		item1 := uuid.New()
		seedModerationItem(ctx, t, pool, userID, item1, time.Date(2026, 12, 8, 12, 0, 0, 0, time.UTC), "7001", nil)

		actor := auth.Actor{UserID: userID, Role: auth.User, SessionIAT: 100, SessionEXP: 1000, TrustedIngress: true}
		cancelCtx, cancel := context.WithCancel(ctx)

		failingStore := &InboxStore{
			Pool: pool,
			beginTx: func(ctx context.Context, opts pgx.TxOptions) (readTx, error) {
				tx, err := pool.BeginTx(ctx, opts)
				if err != nil {
					return nil, err
				}
				return &cancelBeforeCommitTx{
					Tx:     tx,
					cancel: cancel,
				}, nil
			},
		}

		if _, err := failingStore.MarkReadOwned(cancelCtx, actor, item1); !errors.Is(err, domain.ErrUnavailable) {
			t.Fatalf("canceled before commit err = %v, want domain.ErrUnavailable", err)
		}

		var dbVersion int64
		var dbReadAt pgtype.Timestamptz
		if err := pool.QueryRow(ctx, `SELECT version FROM recipient_state WHERE recipient_id=$1`, userID.String()).Scan(&dbVersion); err != nil {
			t.Fatal(err)
		}
		if err := pool.QueryRow(ctx, `SELECT read_at FROM inbox_items WHERE id=$1`, item1.String()).Scan(&dbReadAt); err != nil {
			t.Fatal(err)
		}
		if dbVersion != 1 || dbReadAt.Valid {
			t.Fatalf("rollback failed atomicity: version=%d read_at=%v", dbVersion, dbReadAt)
		}
	})

	t.Run("uncertain_commit_recovers_durably_on_retry", func(t *testing.T) {
		userID := uuid.New()
		seedRecipientState(ctx, t, pool, userID, 1)
		item1 := uuid.New()
		seedModerationItem(ctx, t, pool, userID, item1, time.Date(2026, 12, 8, 12, 30, 0, 0, time.UTC), "8001", nil)

		actor := auth.Actor{UserID: userID, Role: auth.User, SessionIAT: 100, SessionEXP: 1000, TrustedIngress: true}
		uncertainStore := &InboxStore{
			Pool: pool,
			beginTx: func(ctx context.Context, opts pgx.TxOptions) (readTx, error) {
				tx, err := pool.BeginTx(ctx, opts)
				if err != nil {
					return nil, err
				}
				return &uncertainCommitTx{Tx: tx}, nil
			},
		}

		if _, err := uncertainStore.MarkReadOwned(ctx, actor, item1); !errors.Is(err, domain.ErrUnavailable) {
			t.Fatalf("uncertain commit err = %v, want domain.ErrUnavailable", err)
		}

		// Retry against normal store recovers the durably committed read_at without bumping version a second time.
		recovered, err := NewInboxStore(pool).MarkReadOwned(ctx, actor, item1)
		if err != nil {
			t.Fatalf("retry after uncertain commit err: %v", err)
		}
		if recovered.ReadAt.IsZero() || recovered.Version != 2 || recovered.UnreadCount != 0 {
			t.Fatalf("unexpected recovered state: %+v", recovered)
		}
	})
}

type markReadPausingTx struct {
	pgx.Tx
	calls        int
	onFirstQuery func()
}

func (p *markReadPausingTx) QueryRow(ctx context.Context, sql string, args ...any) pgx.Row {
	p.calls++
	if p.calls == 1 && p.onFirstQuery != nil {
		p.onFirstQuery()
	}
	return p.Tx.QueryRow(ctx, sql, args...)
}

type cancelBeforeCommitTx struct {
	pgx.Tx
	cancel context.CancelFunc
}

func (c *cancelBeforeCommitTx) Commit(ctx context.Context) error {
	c.cancel()
	return c.Tx.Commit(ctx)
}

type uncertainCommitTx struct {
	pgx.Tx
}

func (u *uncertainCommitTx) Commit(ctx context.Context) error {
	if err := u.Tx.Commit(ctx); err != nil {
		return err
	}
	return errors.New("simulated uncertain commit network drop")
}
