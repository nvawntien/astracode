package reminder

import (
	"context"
	"errors"
	"strings"
	"sync"
	"testing"
	"time"

	"github.com/google/uuid"
	"go-judge-system/services/notification/internal/domain"
	"go-judge-system/services/notification/internal/domain/entity"
)

type inAppStoreDouble struct {
	recover func(context.Context, entity.Fence) (entity.AttemptState, error)
}

func (d inAppStoreDouble) RecoverPrimary(c context.Context, f entity.Fence) (entity.AttemptState, error) {
	return d.recover(c, f)
}
func (inAppStoreDouble) Claim(context.Context, uuid.UUID, time.Time) (entity.Fence, error) {
	panic("new attempt allocated")
}
func (inAppStoreDouble) RenewCAS(context.Context, entity.Fence, time.Time) error {
	panic("owner changed")
}
func (inAppStoreDouble) StoreDecisionCAS(context.Context, entity.Fence, entity.ReminderDecision) error {
	panic("recovery wrote decision")
}
func (inAppStoreDouble) BeginLaunchCAS(context.Context, entity.Fence, time.Time) error {
	panic("recovery launched")
}
func (inAppStoreDouble) RecordOutcomeCAS(context.Context, entity.Fence, entity.OutcomeEvidence) error {
	panic("recovery invented outcome")
}
func (inAppStoreDouble) ScheduleKnownSafeRetry(context.Context, entity.Fence, time.Time) error {
	panic("recovery scheduled replacement")
}

type inAppBarrierDouble struct {
	admit func(context.Context, time.Time) (time.Duration, error)
}

func (d inAppBarrierDouble) Admit(c context.Context, t time.Time) (time.Duration, error) {
	return d.admit(c, t)
}

type inAppExecutorTrap struct{}

func (inAppExecutorTrap) CommitAuthorized(context.Context, entity.ReminderBinding, entity.Grant, time.Time) (entity.OutcomeEvidence, error) {
	panic("unproven physical execution")
}
func inAppFixture() (entity.ReminderBinding, entity.AttemptState) {
	b := binding()
	b.Channel = entity.InApp
	return b, granted(b, 2)
}
func primaryDouble(t *testing.T, b entity.ReminderBinding, state entity.AttemptState) *InAppRecovery {
	t.Helper()
	return NewInAppRecovery(inAppStoreDouble{recover: func(_ context.Context, f entity.Fence) (entity.AttemptState, error) {
		if f != b.Fence {
			t.Error("wrong recovery fence")
		}
		return state, nil
	}}, nil)
}

func TestInAppAbsentOutcomeStaysRecoveringAcrossExpiry(t *testing.T) {
	b, s := inAppFixture()
	// There is no local clock gate on read-only primary recovery after expiry.
	for _, state := range []entity.AttemptState{s, unknown(b), deferred(b, 1)} {
		got, recovering, err := primaryDouble(t, b, state).Recover(context.Background(), b, state)
		if err != nil || !recovering || got.Outcome != nil {
			t.Fatalf("absence became no-effect proof: %v", err)
		}
	}
}
func TestInAppPrimaryRecoversCommittedAndKnownRollbackEvidence(t *testing.T) {
	b, s := inAppFixture()
	for _, value := range []entity.Outcome{entity.EffectCommitted, entity.EffectNotCommitted, entity.NotStarted} {
		t.Run(string(value), func(t *testing.T) {
			next := outcome(s, value, 0)
			got, recovering, err := primaryDouble(t, b, next).Recover(context.Background(), b, s)
			if err != nil || recovering || got.Outcome == nil || !sameOutcome(*got.Outcome, *next.Outcome) {
				t.Fatalf("lost durable evidence: %v", err)
			}
			got.Outcome.ID = uuid.New()
			if sameOutcome(*got.Outcome, *next.Outcome) {
				t.Fatal("mutable primary alias")
			}
		})
	}
}
func TestInAppPrimaryFailsClosedOnBindingAndEvidenceConflicts(t *testing.T) {
	b, s := inAppFixture()
	known := outcome(s, entity.EffectCommitted, 0)
	cases := map[string]entity.AttemptState{
		"missing prior outcome": s,
		"different effect":      outcome(s, entity.EffectCommitted, 0),
		"SMTP uncertainty":      outcome(s, entity.Indeterminate, 0),
		"regressed decision":    granted(b, 1),
	}
	wrong := clone(known)
	wrong.Decision.Binding.Fence.Generation++
	cases["stale owner"] = wrong
	wrong = clone(known)
	wrong.Outcome.GrantID = uuid.New()
	cases["wrong authorization"] = wrong
	wrong = clone(known)
	wrong.Decision.Grant.NotAfter = wrong.Decision.Grant.NotAfter.Add(-time.Nanosecond)
	cases["mutated grant"] = wrong
	wrong = clone(known)
	wrong.Outcome.RecordedAt = wrong.Outcome.RecordedAt.Add(time.Nanosecond)
	cases["changed durable timestamp"] = wrong
	for name, next := range cases {
		t.Run(name, func(t *testing.T) {
			_, recovering, err := primaryDouble(t, b, next).Recover(context.Background(), b, known)
			if err == nil || !recovering {
				t.Fatal("conflicting primary evidence accepted")
			}
		})
	}
}
func TestInAppExecutionDisabledEvenWithPositiveBarrier(t *testing.T) {
	b, s := inAppFixture()
	calls := 0
	barrier := inAppBarrierDouble{admit: func(_ context.Context, deadline time.Time) (time.Duration, error) {
		calls++
		if !deadline.Equal(s.Decision.Grant.NotAfter) {
			t.Error("immutable deadline changed")
		}
		return time.Second, nil
	}}
	if _, err := ExecuteInApp(context.Background(), b, s, s.Decision.Grant.AuthorizedAt, barrier, inAppExecutorTrap{}); !errors.Is(err, domain.ErrUnapproved) {
		t.Fatalf("duration treated as physical authority: %v", err)
	}
	if calls != 1 {
		t.Fatal("barrier not checked")
	}
	for _, now := range []time.Time{s.Decision.Grant.AuthorizedAt.Add(-time.Nanosecond), s.Decision.Grant.NotAfter, s.Decision.Grant.NotAfter.Add(time.Nanosecond)} {
		if _, err := ExecuteInApp(context.Background(), b, s, now, barrier, inAppExecutorTrap{}); !errors.Is(err, domain.ErrDeadline) {
			t.Fatalf("exclusive deadline: %v", err)
		}
	}
	if calls != 1 {
		t.Fatal("expired execution consulted barrier")
	}
	ended := outcome(s, entity.EffectNotCommitted, 0)
	if _, err := ExecuteInApp(context.Background(), b, ended, s.Decision.Grant.AuthorizedAt, barrier, inAppExecutorTrap{}); !errors.Is(err, domain.ErrConflict) {
		t.Fatal("terminal attempt reopened")
	}
}
func TestInAppRecoverAndReportIsSameAttemptAndIdempotent(t *testing.T) {
	b, s := inAppFixture()
	local := outcome(s, entity.EffectCommitted, 0)
	remote := clone(local)
	remote.Outcome.OutcomeRevision = 11
	remote.Outcome.ContestCommittedAt = local.Outcome.RecordedAt.Add(time.Second)
	calls := 0
	resolves := 0
	authority := authorityDouble{report: func(_ context.Context, e entity.OutcomeEvidence) (entity.AttemptState, error) {
		calls++
		if !sameOutcome(e, *local.Outcome) {
			t.Error("new evidence")
		}
		return entity.AttemptState{}, errors.New("lost response")
	}, resolve: func(_ context.Context, got entity.ReminderBinding, seal bool) (entity.AttemptState, error) {
		resolves++
		if !sameBinding(got, b) || seal {
			t.Error("recovery changed attempt")
		}
		return remote, nil
	}}
	r := NewInAppRecovery(inAppStoreDouble{recover: func(context.Context, entity.Fence) (entity.AttemptState, error) { return local, nil }}, authority)
	got, recovering, err := r.RecoverAndReport(context.Background(), b, s)
	if err != nil || recovering || got.Outcome == nil || !sameOutcome(*got.Outcome, *remote.Outcome) || calls != 1 || resolves != 1 {
		t.Fatalf("report recovery: %v", err)
	}
	// Once authoritative report evidence is durable, an ordinary replay is read-only.
	r.store = inAppStoreDouble{recover: func(context.Context, entity.Fence) (entity.AttemptState, error) { return remote, nil }}
	if _, recovering, err = r.RecoverAndReport(context.Background(), b, remote); err != nil || recovering || calls != 1 {
		t.Fatalf("duplicate report: %v", err)
	}
}
func TestInAppMissingReportAndFailedPrimaryCannotOpenReplacement(t *testing.T) {
	b, s := inAppFixture()
	local := outcome(s, entity.EffectCommitted, 0)
	r := NewInAppRecovery(inAppStoreDouble{recover: func(context.Context, entity.Fence) (entity.AttemptState, error) { return local, nil }}, authorityDouble{report: func(context.Context, entity.OutcomeEvidence) (entity.AttemptState, error) { return s, nil }})
	got, recovering, err := r.RecoverAndReport(context.Background(), b, s)
	if !errors.Is(err, domain.ErrUnavailable) || recovering || got.Outcome == nil || !sameOutcome(*got.Outcome, *local.Outcome) {
		t.Fatalf("local effect lost: %v", err)
	}
	for _, private := range []error{errors.New("private-address@example.invalid secret"), domain.ErrStaleFence, context.DeadlineExceeded} {
		r.store = inAppStoreDouble{recover: func(context.Context, entity.Fence) (entity.AttemptState, error) {
			return entity.AttemptState{}, private
		}}
		_, recovering, err := r.Recover(context.Background(), b, s)
		if err == nil || !recovering || strings.Contains(err.Error(), "private-address") {
			t.Fatalf("unsafe failed recovery: %v", err)
		}
	}
}
func TestInAppCancellationAndConcurrentRecoveryCopies(t *testing.T) {
	b, s := inAppFixture()
	next := outcome(s, entity.EffectCommitted, 0)
	r := primaryDouble(t, b, next)
	ctx, cancel := context.WithCancel(context.Background())
	cancel()
	if _, recovering, err := r.Recover(ctx, b, s); !errors.Is(err, context.Canceled) || !recovering {
		t.Fatal("ignored caller cancellation")
	}
	var wg sync.WaitGroup
	for i := 0; i < 12; i++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			got, _, err := r.Recover(context.Background(), b, s)
			if err != nil {
				t.Error(err)
				return
			}
			got.Decision.Grant.ID = uuid.New()
			got.Outcome.ID = uuid.New()
		}()
	}
	wg.Wait()
	if next.Decision.Grant.ID != s.Decision.Grant.ID {
		t.Fatal("recovery mutated durable grant")
	}
}

func TestInAppBarrierAndPrimaryCancellationAreBounded(t *testing.T) {
	b, s := inAppFixture()
	ctx, cancel := context.WithCancel(context.Background())
	barrier := inAppBarrierDouble{admit: func(c context.Context, _ time.Time) (time.Duration, error) {
		if _, ok := c.Deadline(); !ok {
			t.Fatal("unbounded barrier")
		}
		cancel()
		return time.Second, nil
	}}
	if _, err := ExecuteInApp(ctx, b, s, s.Decision.Grant.AuthorizedAt, barrier, inAppExecutorTrap{}); !errors.Is(err, context.Canceled) {
		t.Fatalf("barrier cancellation ignored: %v", err)
	}
	primaryCtx, primaryCancel := context.WithCancel(context.Background())
	r := NewInAppRecovery(inAppStoreDouble{recover: func(c context.Context, _ entity.Fence) (entity.AttemptState, error) {
		if _, ok := c.Deadline(); !ok {
			t.Fatal("unbounded primary")
		}
		primaryCancel()
		return outcome(s, entity.EffectCommitted, 0), nil
	}}, nil)
	if _, recovering, err := r.Recover(primaryCtx, b, s); !errors.Is(err, context.Canceled) || !recovering {
		t.Fatalf("cancelled primary advertised evidence: %v", err)
	}
}
