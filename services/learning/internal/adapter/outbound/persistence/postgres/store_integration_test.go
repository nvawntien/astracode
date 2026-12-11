package postgres

import (
	"context"
	"crypto/sha256"
	"database/sql"
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"reflect"
	"runtime"
	"strconv"
	"sync"
	"sync/atomic"
	"testing"
	"time"

	"go-judge-system/pkg/contenttrack"
	"go-judge-system/pkg/rbac"
	"go-judge-system/services/learning/internal/application"
	"go-judge-system/services/learning/internal/domain"
)

// Only the dedicated disposable fixture runner opts in; no configurable DSN or
// production database is accepted. All writes use a restricted DML-only role.
func TestLearningPostgres(t *testing.T) {
	port := os.Getenv("ASTRACODE_LEARNING_TEST_PGPORT")
	if port == "" {
		t.Skip("requires isolated PostgreSQL 15.6 candidate fixture; see module README")
	}
	n, err := strconv.Atoi(port)
	if err != nil || n < 1 || n > 65535 {
		t.Fatal("invalid fixture loopback port")
	}
	dsn := fmt.Sprintf("host=127.0.0.1 port=%d user=learning_fixture password=disposable_learning_fixture dbname=learning_persistence_test sslmode=disable connect_timeout=5", n)
	open := func() *sql.DB {
		db, err := sql.Open("pgx", dsn)
		check(t, err)
		db.SetMaxOpenConns(8)
		t.Cleanup(func() { db.Close() })
		return db
	}
	db := open()
	other := open()
	var version int
	var role, database, comment string
	var super, create bool
	check(t, db.QueryRow(`SELECT current_setting('server_version_num')::int,current_user,current_database(),shobj_description(oid,'pg_database') FROM pg_database WHERE datname=current_database()`).Scan(&version, &role, &database, &comment))
	check(t, db.QueryRow(`SELECT rolsuper,has_schema_privilege(current_user,'public','CREATE') FROM pg_roles WHERE rolname=current_user`).Scan(&super, &create))
	_, source, _, _ := runtime.Caller(0)
	candidate, err := os.ReadFile(filepath.Join(filepath.Dir(source), "../../../../../../../openspec/changes/add-learning-roadmaps/contracts/learning-schema.sql"))
	check(t, err)
	expected := fmt.Sprintf("AstraCode disposable Learning candidate %x", sha256.Sum256(candidate))
	if version != 150006 || role != "learning_fixture" || database != "learning_persistence_test" || comment != expected || super || create {
		t.Fatal("database is not the exact isolated candidate fixture with restricted runtime role")
	}
	var rows int
	check(t, db.QueryRow(`SELECT (SELECT count(*) FROM public.learning_roadmaps)+(SELECT count(*) FROM public.learning_progress)+(SELECT count(*) FROM public.learning_solved_items)`).Scan(&rows))
	if rows != 0 {
		t.Fatal("fixture is not empty")
	}
	ctx, cancel := context.WithTimeout(context.Background(), 45*time.Second)
	defer cancel()
	fresh := func() *Store {
		_, err := db.ExecContext(ctx, `DELETE FROM public.learning_solved_items; DELETE FROM public.learning_progress; DELETE FROM public.learning_roadmaps`)
		check(t, err)
		return New(db)
	}

	t.Run("AllPortsRoundTripIsolationAndRemovedMarks", func(t *testing.T) {
		store := fresh()
		r := roadmap()
		check(t, store.Transact(ctx, func(tx application.Tx) error {
			_, err := tx.Roadmap("missing")
			if !errors.Is(err, application.ErrNotFound) {
				return fmt.Errorf("missing roadmap: %w", err)
			}
			p, err := tx.Progress("alice", "missing")
			if err != nil {
				return err
			}
			if p.Followed || len(p.ReadingDone) != 0 {
				return errors.New("nonempty missing progress")
			}
			ids, err := tx.Followed("alice")
			if err != nil {
				return err
			}
			if len(ids) != 0 {
				return errors.New("nonempty missing follows")
			}
			facts, err := tx.Solved("alice")
			if err != nil {
				return err
			}
			if len(facts) != 0 {
				return errors.New("nonempty missing facts")
			}
			if err = tx.PutRoadmap(r); err != nil {
				return err
			}
			if err = tx.PutProgress("alice", r.ID, domain.Progress{Followed: true, ReadingDone: map[string]bool{"a": true, "removed": true}}); err != nil {
				return err
			}
			if err = tx.PutProgress("bob", r.ID, domain.Progress{ReadingDone: map[string]bool{"b": true}}); err != nil {
				return err
			}
			if err = tx.PutProgress("alice", "absent", domain.Progress{}); err != nil {
				return err
			}
			for _, user := range []string{"alice", "bob"} {
				if err = tx.MarkSolved(user, domain.Item{Kind: domain.Problem, ID: "same"}); err != nil {
					return err
				}
			}
			for range 2 {
				if err = tx.MarkSolved("alice", domain.Item{Kind: domain.Quiz, ID: "same"}); err != nil {
					return err
				}
			}
			return nil
		}))
		// A separate Store/pool must see durable data and preserve authored slice order.
		check(t, New(other).Transact(ctx, func(tx application.Tx) error {
			got, err := tx.Roadmap(r.ID)
			if err != nil {
				return err
			}
			if !reflect.DeepEqual(got, r) {
				t.Fatalf("roundtrip definition differs: %+v", got)
			}
			p, err := tx.Progress("alice", r.ID)
			if err != nil {
				return err
			}
			if !p.Followed || !p.ReadingDone["a"] || !p.ReadingDone["removed"] || p.ReadingDone["b"] {
				t.Fatal("progress isolation failed")
			}
			bob, err := tx.Progress("bob", r.ID)
			if err != nil {
				return err
			}
			if bob.Followed || bob.ReadingDone["a"] || !bob.ReadingDone["b"] {
				t.Fatal("bob progress differs")
			}
			ids, err := tx.Followed("alice")
			if err != nil {
				return err
			}
			if !reflect.DeepEqual(ids, []string{r.ID}) {
				t.Fatal("follow scope failed")
			}
			ids, err = tx.Followed("bob")
			if err != nil {
				return err
			}
			if len(ids) != 0 {
				t.Fatal("follow leaked")
			}
			facts, err := tx.Solved("alice")
			if err != nil {
				return err
			}
			if len(facts) != 2 {
				t.Fatal("kind-sensitive fact key lost")
			}
			facts, err = tx.Solved("bob")
			if err != nil {
				return err
			}
			if len(facts) != 1 {
				t.Fatal("facts leaked across users")
			}
			got.Nodes = got.Nodes[1:]
			return tx.PutRoadmap(got)
		}))
		check(t, store.Transact(ctx, func(tx application.Tx) error {
			p, err := tx.Progress("alice", r.ID)
			if err != nil {
				return err
			}
			if !p.ReadingDone["removed"] || !p.ReadingDone["a"] {
				t.Fatal("definition replacement removed marks")
			}
			return nil
		}))
	})

	t.Run("CallbackSQLErrorContextAndPanicRollback", func(t *testing.T) {
		store := fresh()
		sentinel := errors.New("callback refused")
		err := store.Transact(ctx, func(tx application.Tx) error {
			if err := tx.PutRoadmap(roadmap()); err != nil {
				return err
			}
			if err := tx.PutProgress("alice", "r", domain.Progress{Followed: true}); err != nil {
				return err
			}
			if err := tx.MarkSolved("alice", domain.Item{Kind: domain.Quiz, ID: "q"}); err != nil {
				return err
			}
			return sentinel
		})
		if !errors.Is(err, sentinel) {
			t.Fatalf("callback error lost: %v", err)
		}
		err = store.Transact(ctx, func(tx application.Tx) error {
			if err := tx.PutRoadmap(roadmap()); err != nil {
				return err
			}
			return tx.MarkSolved("alice", domain.Item{Kind: "invalid", ID: "q"})
		})
		if err == nil {
			t.Fatal("SQL constraint failure swallowed")
		}
		cancelled, stop := context.WithCancel(ctx)
		err = store.Transact(cancelled, func(tx application.Tx) error {
			if err := tx.PutRoadmap(roadmap()); err != nil {
				return err
			}
			stop()
			return nil
		})
		if err == nil {
			t.Fatal("context cancellation swallowed")
		}
		stop()
		func() {
			defer func() {
				if recover() != "panic-marker" {
					t.Error("callback panic not propagated")
				}
			}()
			_ = store.Transact(ctx, func(tx application.Tx) error {
				if err := tx.PutRoadmap(roadmap()); err != nil {
					return err
				}
				panic("panic-marker")
			})
		}()
		check(t, New(other).Transact(ctx, func(tx application.Tx) error {
			_, err := tx.Roadmap("r")
			if !errors.Is(err, application.ErrNotFound) {
				t.Fatal("rolled-back roadmap remained")
			}
			p, err := tx.Progress("alice", "r")
			if err != nil {
				return err
			}
			facts, err := tx.Solved("alice")
			if err != nil {
				return err
			}
			if p.Followed || len(facts) != 0 {
				t.Fatal("rolled-back personal data remained")
			}
			return nil
		}))
	})

	t.Run("ConcurrentProgressFactsAndAbsentCreate", func(t *testing.T) {
		store := fresh()
		second := New(other)
		service := application.New(store)
		actor := application.Actor{UserID: "alice", Role: rbac.RoleUser}
		staff := application.Actor{UserID: "author", Role: rbac.RoleModerator}
		def := application.Definition{ID: "r", Title: "Roadmap", Track: contenttrack.DSA, Published: true, Nodes: []domain.Node{{ID: "a", Title: "A", Reading: "read"}, {ID: "b", Title: "B", Reading: "read"}}}
		var wg sync.WaitGroup
		errs := make(chan error, 40)
		var creates, conflicts atomic.Int32
		for i := range 8 {
			wg.Add(1)
			go func(i int) {
				defer wg.Done()
				s := store
				if i%2 == 1 {
					s = second
				}
				err := application.New(s).Create(ctx, staff, def)
				if err == nil {
					creates.Add(1)
				} else if errors.Is(err, application.ErrConflict) {
					conflicts.Add(1)
				} else {
					errs <- err
				}
			}(i)
		}
		wg.Wait()
		if creates.Load() != 1 || conflicts.Load() != 7 {
			t.Fatalf("creates %d conflicts %d", creates.Load(), conflicts.Load())
		}
		for i := range 24 {
			wg.Add(1)
			go func(i int) {
				defer wg.Done()
				s := store
				if i%2 == 1 {
					s = second
				}
				svc := application.New(s)
				if err := svc.Follow(ctx, actor, "r", true, time.Unix(123, 0)); err != nil {
					errs <- err
					return
				}
				node := "a"
				if i%2 == 1 {
					node = "b"
				}
				if err := svc.MarkReading(ctx, actor, "r", node, time.Unix(123, 0)); err != nil {
					errs <- err
					return
				}
				if err := application.NewPracticeProjection(s).ApplySolved(ctx, actor.UserID, domain.Item{Kind: domain.Problem, ID: fmt.Sprintf("item-%d", i%6)}); err != nil {
					errs <- err
				}
			}(i)
		}
		wg.Wait()
		close(errs)
		for err := range errs {
			check(t, err)
		}
		view, err := service.Read(ctx, actor, "r", time.Unix(123, 0))
		check(t, err)
		if !view.Followed || view.Completed != 2 || view.Next != nil {
			t.Fatal("lost concurrent follow/reading update")
		}
		check(t, store.Transact(ctx, func(tx application.Tx) error {
			facts, err := tx.Solved("alice")
			if err != nil {
				return err
			}
			if len(facts) != 6 {
				t.Fatal("lost distinct fact or inflated duplicate")
			}
			facts, err = tx.Solved("bob")
			if err != nil {
				return err
			}
			if len(facts) != 0 {
				t.Fatal("concurrent fact leaked")
			}
			return nil
		}))
	})

	t.Run("SnapshotAndSuccessorSeeCommittedDefinitionAndSharedFacts", func(t *testing.T) {
		store := fresh()
		check(t, store.Transact(ctx, func(tx application.Tx) error { return tx.PutRoadmap(roadmap()) }))
		// Pin separate pool to one backend so pg_stat_activity can prove it is waiting.
		other.SetMaxOpenConns(1)
		defer other.SetMaxOpenConns(8)
		var pid int
		check(t, other.QueryRowContext(ctx, `SELECT pg_backend_pid()`).Scan(&pid))
		held := make(chan struct{})
		release := make(chan struct{})
		var releaseOnce sync.Once
		unlock := func() { releaseOnce.Do(func() { close(release) }) }
		defer unlock()
		firstDone := make(chan error, 1)
		secondDone := make(chan error, 1)
		go func() {
			firstDone <- store.Transact(ctx, func(tx application.Tx) error {
				before, err := tx.Roadmap("r")
				if err != nil {
					return err
				}
				close(held)
				<-release
				after, err := tx.Roadmap("r")
				if err != nil {
					return err
				}
				facts, err := tx.Solved("alice")
				if err != nil {
					return err
				}
				if !reflect.DeepEqual(before, after) || len(facts) != 0 {
					return errors.New("transaction snapshot changed")
				}
				after.Title = "committed-before-successor"
				if err = tx.PutRoadmap(after); err != nil {
					return err
				}
				return tx.MarkSolved("alice", domain.Item{Kind: domain.Problem, ID: "shared"})
			})
		}()
		<-held
		go func() {
			secondDone <- New(other).Transact(ctx, func(tx application.Tx) error {
				r, err := tx.Roadmap("r")
				if err != nil {
					return err
				}
				facts, err := tx.Solved("alice")
				if err != nil {
					return err
				}
				if r.Title != "committed-before-successor" || !facts[domain.Item{Kind: domain.Problem, ID: "shared"}] {
					return errors.New("successor read a pre-lock snapshot")
				}
				r.Nodes = r.Nodes[1:]
				if err = tx.PutRoadmap(r); err != nil {
					return err
				}
				return tx.MarkSolved("alice", domain.Item{Kind: domain.Quiz, ID: "shared"})
			})
		}()
		waitForAdvisoryLock(t, ctx, db, pid)
		unlock()
		check(t, <-firstDone)
		check(t, <-secondDone)
		check(t, store.Transact(ctx, func(tx application.Tx) error {
			r, err := tx.Roadmap("r")
			if err != nil {
				return err
			}
			facts, err := tx.Solved("alice")
			if err != nil {
				return err
			}
			if len(r.Nodes) != 1 || len(facts) != 2 {
				t.Fatal("definition/fact pair did not commit")
			}
			return nil
		}))
	})

	t.Run("CancellationWhileWaitingDoesNotRunCallback", func(t *testing.T) {
		store := fresh()
		other.SetMaxOpenConns(1)
		defer other.SetMaxOpenConns(8)
		var pid int
		check(t, other.QueryRowContext(ctx, `SELECT pg_backend_pid()`).Scan(&pid))
		held := make(chan struct{})
		release := make(chan struct{})
		var releaseOnce sync.Once
		unlock := func() { releaseOnce.Do(func() { close(release) }) }
		defer unlock()
		done := make(chan error, 1)
		go func() {
			done <- store.Transact(ctx, func(tx application.Tx) error { close(held); <-release; return nil })
		}()
		<-held
		blocked, cancel := context.WithCancel(ctx)
		defer cancel()
		var ran atomic.Bool
		waiter := make(chan error, 1)
		go func() {
			waiter <- New(other).Transact(blocked, func(tx application.Tx) error { ran.Store(true); return nil })
		}()
		waitForAdvisoryLock(t, ctx, db, pid)
		cancel()
		err := <-waiter
		unlock()
		check(t, <-done)
		if err == nil || ran.Load() {
			t.Fatal("cancelled lock wait ran callback or returned success")
		}
		check(t, New(other).Transact(ctx, func(tx application.Tx) error {
			return tx.MarkSolved("alice", domain.Item{Kind: domain.Problem, ID: "after-cancel"})
		}))
	})
}
func roadmap() domain.Roadmap {
	return domain.Roadmap{ID: "r", Title: "Roadmap", OwnerID: "staff", Track: contenttrack.DSA, Published: true, Nodes: []domain.Node{
		{ID: "b", Title: "B", Reading: "PRIVATE_B", Prerequisites: []string{"a"}, Practice: []domain.Item{{Kind: domain.Quiz, ID: "same"}}},
		{ID: "a", Title: "A", Reading: "PRIVATE_A", Practice: []domain.Item{{Kind: domain.Problem, ID: "same"}}, Resources: []domain.Resource{{Title: "external", URL: "https://example.org/guide"}}},
	}}
}
func check(t *testing.T, err error) {
	t.Helper()
	if err != nil {
		t.Fatal(err)
	}
}
func waitForAdvisoryLock(t *testing.T, ctx context.Context, db *sql.DB, pid int) {
	t.Helper()
	deadline := time.NewTimer(5 * time.Second)
	defer deadline.Stop()
	ticker := time.NewTicker(10 * time.Millisecond)
	defer ticker.Stop()
	for {
		var waiting bool
		check(t, db.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM pg_locks WHERE pid=$1 AND locktype='advisory' AND NOT granted)`, pid).Scan(&waiting))
		if waiting {
			return
		}
		select {
		case <-deadline.C:
			t.Fatal("successor did not wait for database advisory lock")
		case <-ctx.Done():
			t.Fatal(ctx.Err())
		case <-ticker.C:
		}
	}
}
