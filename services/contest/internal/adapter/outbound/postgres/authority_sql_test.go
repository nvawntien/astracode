//go:build contest_sql

package postgres

import (
	"context"
	"crypto/rand"
	"encoding/hex"
	"encoding/json"
	"errors"
	"os"
	"path/filepath"
	"reflect"
	"testing"
	"time"

	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/stdlib"

	"go-judge-system/services/contest/internal/application"
	"go-judge-system/services/contest/internal/domain"
)

func TestAuthorityPostgreSQLRecoversGrantOutcomeAndSeal(t *testing.T) {
	dsn := os.Getenv("CONTEST_SQL_DSN")
	if os.Getenv("CONTEST_DISPOSABLE_SQL_FIXTURE") != "1" || dsn == "" {
		t.Skip("set CONTEST_DISPOSABLE_SQL_FIXTURE=1 and CONTEST_SQL_DSN for a disposable PostgreSQL database")
	}
	config, err := pgx.ParseConfig(dsn)
	if err != nil {
		t.Fatal("invalid PostgreSQL fixture configuration")
	}
	ctx, cancel := context.WithTimeout(context.Background(), 20*time.Second)
	defer cancel()

	var suffix [8]byte
	if _, err := rand.Read(suffix[:]); err != nil {
		t.Fatal(err)
	}
	schema := "contest_authority_fixture_" + hex.EncodeToString(suffix[:])
	control := stdlib.OpenDB(*config)
	t.Cleanup(func() { _ = control.Close() })
	if _, err := control.ExecContext(ctx, "CREATE SCHEMA "+schema); err != nil {
		t.Fatal("cannot create PostgreSQL fixture schema")
	}
	t.Cleanup(func() {
		cleanupCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
		defer cancel()
		if _, err := control.ExecContext(cleanupCtx, "DROP SCHEMA "+schema+" CASCADE"); err != nil {
			t.Error("cannot remove PostgreSQL fixture schema")
		}
	})

	fixtureConfig := config.Copy()
	fixtureConfig.RuntimeParams["search_path"] = schema
	fixtureConfig.DefaultQueryExecMode = pgx.QueryExecModeSimpleProtocol
	db := stdlib.OpenDB(*fixtureConfig)
	t.Cleanup(func() { _ = db.Close() })
	ddl, err := os.ReadFile(filepath.Join("..", "..", "..", "..", "candidate", "schema.sql"))
	if err != nil {
		t.Fatal(err)
	}
	if _, err := db.ExecContext(ctx, string(ddl)); err != nil {
		t.Fatalf("install candidate SQL: %v", err)
	}

	const idPrefix = "b7e97d4c-88dc-4c50-9cd0-0000000000"
	reminder := domain.Reminder{
		ID: idPrefix + "01", FactID: idPrefix + "02", ContestID: idPrefix + "03",
		Revision: 1 << 32, UserID: idPrefix + "04",
	}
	var startsAt time.Time
	store := New(db, nil)
	if err := store.Transact(ctx, reminder.ContestID, func(tx application.Tx) error {
		now, err := tx.Now()
		if err != nil {
			return err
		}
		startsAt = now.Add(5 * time.Minute)
		if err := tx.SaveContest(domain.Contest{ID: reminder.ContestID, CurrentRevision: reminder.Revision}); err != nil {
			return err
		}
		if err := tx.InsertSchedule(domain.Schedule{
			Revision: reminder.Revision, StartsAt: startsAt, EndsAt: startsAt.Add(90 * time.Minute),
		}); err != nil {
			return err
		}
		return tx.InsertRegistration(domain.Registration{ID: idPrefix + "05", UserID: reminder.UserID})
	}); err != nil {
		t.Fatalf("seed Contest fixture: %v", err)
	}

	// This slice consumes reminder records. The scheduler and its owning
	// publication are separate, so seed a single synthetic reminder directly.
	body, err := json.Marshal(reminder)
	if err != nil {
		t.Fatal(err)
	}
	if _, err := db.ExecContext(ctx, `INSERT INTO contest_reminders
		(contest_id, revision, user_id, reminder_id, fact_id, body) VALUES ($1, $2, $3, $4, $5, $6::jsonb)`,
		reminder.ContestID, reminder.Revision, reminder.UserID, reminder.ID, reminder.FactID, string(body)); err != nil {
		t.Fatalf("seed reminder fixture: %v", err)
	}

	const caller = application.NotificationReminderCaller
	const authorizationID = idPrefix + "06"
	lost := &discardedCommit{Store: store, next: true}
	authority := application.NewReminderAuthority(lost, func() (string, error) { return authorizationID, nil })
	recovery := application.NewReminderAuthority(New(db, nil), nil)
	binding := domain.Binding{
		ContestID: reminder.ContestID, Revision: reminder.Revision, StartsAt: startsAt, UserID: reminder.UserID,
		ReminderID: reminder.ID, DeliveryID: idPrefix + "07", Channel: domain.Email,
		AttemptID: idPrefix + "08", WorkerFence: "email-fixture",
	}
	if state, err := authority.AuthorizeReminderAttempt(ctx, caller, binding); !errors.Is(err, application.ErrUnavailable) || state.Decision.Grant != nil {
		t.Fatalf("lost grant response: %v", err)
	}
	recovered, err := recovery.ResolveReminderAttempt(ctx, caller, binding, domain.Observe)
	grant := recovered.Decision.Grant
	if err != nil || recovered.Decision.Class != domain.Granted || recovered.Decision.Revision != 1 ||
		grant == nil || grant.ID != authorizationID || !grant.NotAfter.Equal(grant.AuthorizedAt.Add(30*time.Second)) {
		t.Fatalf("recover grant: %+v, %v", recovered.Decision, err)
	}

	report := domain.OutcomeReport{
		AuthorizationID: authorizationID, Kind: domain.NotStarted,
		EvidenceID: idPrefix + "09", RecordedAt: grant.AuthorizedAt.Add(789 * time.Nanosecond),
	}
	lost.next = true
	if state, err := authority.RecordReminderAttemptOutcome(ctx, caller, binding, report); !errors.Is(err, application.ErrUnavailable) || state.Outcome != nil {
		t.Fatalf("lost outcome response: %v", err)
	}
	observed, err := recovery.ResolveReminderAttempt(ctx, caller, binding, domain.Observe)
	if err != nil || observed.Outcome == nil || observed.Outcome.Revision != 1 ||
		!observed.Outcome.Report.RecordedAt.Equal(report.RecordedAt) {
		t.Fatalf("recover outcome: %+v, %v", observed.Outcome, err)
	}
	repeated, err := recovery.RecordReminderAttemptOutcome(ctx, caller, binding, report)
	if err != nil || !reflect.DeepEqual(repeated, observed) {
		t.Fatalf("idempotent outcome report: %v", err)
	}

	binding.Channel = domain.InApp
	binding.AttemptID, binding.DeliveryID, binding.WorkerFence = idPrefix+"10", idPrefix+"11", "in-app-fixture"
	binding.PredecessorAttemptID = idPrefix + "12"
	deferred, err := authority.AuthorizeReminderAttempt(ctx, caller, binding)
	if err != nil || deferred.Decision.Class != domain.DeferredNoGrant || deferred.Decision.Revision != 1 {
		t.Fatalf("commit predecessor deferral: %+v, %v", deferred.Decision, err)
	}
	alternateBinding := binding
	alternateBinding.StartsAt = binding.StartsAt.In(time.FixedZone("fixture offset", 3600))
	sealed, err := authority.ResolveReminderAttempt(ctx, caller, alternateBinding, domain.SealNoGrant)
	if err != nil || sealed.Decision.Class != domain.ClosedNoGrant || sealed.Decision.Revision != 2 {
		t.Fatalf("commit terminal seal: %+v, %v", sealed.Decision, err)
	}
	authorizedAfterSeal, err := recovery.AuthorizeReminderAttempt(ctx, caller, binding)
	if err != nil || !reflect.DeepEqual(authorizedAfterSeal.Decision, sealed.Decision) {
		t.Fatalf("recover terminal seal from delayed authorize: %+v, %v", authorizedAfterSeal.Decision, err)
	}
}

type discardedCommit struct {
	application.Store
	next bool
}

func (s *discardedCommit) Transact(ctx context.Context, contestID string, fn func(application.Tx) error) error {
	err := s.Store.Transact(ctx, contestID, fn)
	if err == nil && s.next {
		s.next = false
		return application.ErrUnavailable
	}
	return err
}
