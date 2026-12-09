package reminder

import (
	"context"
	"errors"
	"reflect"
	"strings"
	"sync"
	"testing"
	"time"

	"github.com/google/uuid"
	"go-judge-system/services/notification/internal/domain"
	"go-judge-system/services/notification/internal/domain/entity"
)

type authorityDouble struct {
	authorize func(context.Context, entity.ReminderBinding) (entity.AttemptState, error)
	resolve   func(context.Context, entity.ReminderBinding, bool) (entity.AttemptState, error)
	report    func(context.Context, entity.OutcomeEvidence) (entity.AttemptState, error)
}

func (d authorityDouble) Authorize(c context.Context, b entity.ReminderBinding) (entity.AttemptState, error) {
	return d.authorize(c, b)
}
func (d authorityDouble) Resolve(c context.Context, b entity.ReminderBinding, s bool) (entity.AttemptState, error) {
	return d.resolve(c, b, s)
}
func (d authorityDouble) RecordOutcome(c context.Context, o entity.OutcomeEvidence) (entity.AttemptState, error) {
	return d.report(c, o)
}
func binding() entity.ReminderBinding {
	return entity.ReminderBinding{Fence: entity.Fence{DeliveryID: uuid.New(), AttemptID: uuid.New(), OwnerID: uuid.New(), Generation: 7}, ReminderID: uuid.New(), ContestID: uuid.New(), RecipientID: uuid.New(), ScheduleRevision: 9, Channel: entity.Email, Kind: entity.ThirtyMinute, StartsAt: time.Date(2030, 1, 2, 9, 0, 0, 123456789, time.UTC)}
}
func unknown(b entity.ReminderBinding) entity.AttemptState {
	return entity.AttemptState{Decision: entity.ReminderDecision{Binding: b, Decision: entity.DecisionUnknown, Category: entity.RecoveryUnknown}}
}
func deferred(b entity.ReminderBinding, rev int64) entity.AttemptState {
	s := unknown(b)
	s.Decision.Decision = entity.DecisionDeferred
	s.Decision.Category = entity.PredecessorUnresolved
	s.Decision.Revision = rev
	s.Decision.ObservedAt = b.StartsAt.Add(-time.Minute)
	return s
}
func granted(b entity.ReminderBinding, rev int64) entity.AttemptState {
	s := deferred(b, rev)
	s.Decision.Decision = entity.DecisionGranted
	s.Decision.Category = entity.Eligible
	s.Decision.Grant = &entity.Grant{ID: uuid.New(), AuthorizedAt: b.StartsAt.Add(-time.Minute), StartsAt: b.StartsAt, NotAfter: b.StartsAt.Add(-30 * time.Second)}
	return s
}
func outcome(s entity.AttemptState, value entity.Outcome, rev int64) entity.AttemptState {
	s = clone(s)
	o := entity.OutcomeEvidence{ID: uuid.New(), Binding: s.Decision.Binding, GrantID: s.Decision.Grant.ID, Outcome: value, RecordedAt: s.Decision.Grant.AuthorizedAt.Add(time.Second), OutcomeRevision: rev}
	if rev > 0 {
		o.ContestCommittedAt = o.RecordedAt.Add(time.Second)
	}
	s.Outcome = &o
	return s
}
func observe(t *testing.T, b entity.ReminderBinding, next entity.AttemptState) *AttemptRecovery {
	t.Helper()
	return NewAttemptRecovery(authorityDouble{resolve: func(_ context.Context, got entity.ReminderBinding, _ bool) (entity.AttemptState, error) {
		if !sameBinding(b, got) {
			t.Fatal("attempt binding changed")
		}
		return clone(next), nil
	}})
}
func expectError(t *testing.T, err, want error) {
	t.Helper()
	if !errors.Is(err, want) {
		t.Fatalf("error=%v, want %v", err, want)
	}
}

func TestAttemptLostAuthorizeRecoversSameAttempt(t *testing.T) {
	b := binding()
	want := granted(b, 2)
	calls := []string{}
	r := NewAttemptRecovery(authorityDouble{
		authorize: func(ctx context.Context, got entity.ReminderBinding) (entity.AttemptState, error) {
			calls = append(calls, "authorize")
			if !sameBinding(b, got) {
				t.Fatal("new binding")
			}
			end, ok := ctx.Deadline()
			if !ok || time.Until(end) > 2*time.Second {
				t.Fatal("unbounded call")
			}
			return entity.AttemptState{}, errors.New("private unavailable marker")
		},
		resolve: func(_ context.Context, got entity.ReminderBinding, seal bool) (entity.AttemptState, error) {
			calls = append(calls, "resolve")
			if seal || !sameBinding(b, got) {
				t.Fatal("recovery changed identity/intent")
			}
			return want, nil
		},
	})
	got, err := r.Authorize(context.Background(), b, deferred(b, 1))
	if err != nil {
		t.Fatal(err)
	}
	if !sameDecision(got.Decision, want.Decision) || !reflect.DeepEqual(calls, []string{"authorize", "resolve"}) {
		t.Fatal("same-attempt recovery failed")
	}
	got.Decision.Grant.ID = uuid.Nil
	if want.Decision.Grant.ID == uuid.Nil {
		t.Fatal("returned pointer aliases dependency evidence")
	}
}
func TestAttemptLostAuthorizeUnknownDoesNotProveNoGrant(t *testing.T) {
	b := binding()
	r := NewAttemptRecovery(authorityDouble{authorize: func(context.Context, entity.ReminderBinding) (entity.AttemptState, error) {
		return entity.AttemptState{}, domain.ErrUnavailable
	}, resolve: func(_ context.Context, got entity.ReminderBinding, seal bool) (entity.AttemptState, error) {
		if seal || !sameBinding(got, b) {
			t.Fatal("automatic seal or replacement")
		}
		return unknown(b), nil
	}})
	s, err := r.Authorize(context.Background(), b, unknown(b))
	if err != nil {
		t.Fatal(err)
	}
	if s.Decision.Decision != entity.DecisionUnknown || s.Decision.Grant != nil {
		t.Fatal("unknown gained authority")
	}
}
func TestAttemptDeferredReevaluationAndSealRace(t *testing.T) {
	b := binding()
	old := deferred(b, 1)
	for _, kind := range []entity.DecisionClass{entity.DecisionGranted, entity.DecisionClosed, entity.DecisionDenied} {
		t.Run(string(kind), func(t *testing.T) {
			next := granted(b, 2)
			if kind != entity.DecisionGranted {
				next = deferred(b, 2)
				next.Decision.Decision = kind
				next.Decision.Category = entity.Sealed
				if kind == entity.DecisionDenied {
					next.Decision.Category = entity.RegistrationIneligible
				}
			}
			r := NewAttemptRecovery(authorityDouble{resolve: func(_ context.Context, got entity.ReminderBinding, seal bool) (entity.AttemptState, error) {
				if !seal || !sameBinding(got, b) {
					t.Fatal("wrong seal binding")
				}
				return next, nil
			}})
			got, err := r.Resolve(context.Background(), b, old, true)
			if err != nil || !sameDecision(got.Decision, next.Decision) {
				t.Fatalf("race result lost: %v", err)
			}
		})
	}
}
func TestAttemptTerminalAuthorizeIsAuditOnlyAndDoesNotRenew(t *testing.T) {
	b := binding()
	s := granted(b, 1)
	r := NewAttemptRecovery(authorityDouble{})
	got, err := r.Authorize(context.Background(), b, s)
	if err != nil || !sameDecision(got.Decision, s.Decision) {
		t.Fatal("immutable grant was renewed")
	}
}
func TestAttemptBindingMismatchEveryFieldFailsClosed(t *testing.T) {
	b := binding()
	old := unknown(b)
	changes := map[string]func(*entity.ReminderBinding){
		"delivery": func(v *entity.ReminderBinding) { v.Fence.DeliveryID = uuid.New() }, "attempt": func(v *entity.ReminderBinding) { v.Fence.AttemptID = uuid.New() }, "owner": func(v *entity.ReminderBinding) { v.Fence.OwnerID = uuid.New() }, "generation": func(v *entity.ReminderBinding) { v.Fence.Generation++ }, "reminder": func(v *entity.ReminderBinding) { v.ReminderID = uuid.New() }, "contest": func(v *entity.ReminderBinding) { v.ContestID = uuid.New() }, "recipient": func(v *entity.ReminderBinding) { v.RecipientID = uuid.New() }, "predecessor": func(v *entity.ReminderBinding) { v.PredecessorID = uuid.New() }, "revision": func(v *entity.ReminderBinding) { v.ScheduleRevision++ }, "channel": func(v *entity.ReminderBinding) { v.Channel = entity.InApp }, "kind": func(v *entity.ReminderBinding) { v.Kind = "other" }, "start_nanosecond": func(v *entity.ReminderBinding) { v.StartsAt = v.StartsAt.Add(time.Nanosecond) },
	}
	for name, change := range changes {
		t.Run(name, func(t *testing.T) {
			next := granted(b, 1)
			change(&next.Decision.Binding)
			_, err := observe(t, b, next).Resolve(context.Background(), b, old, false)
			expectError(t, err, domain.ErrConflict)
			if old.Decision.Decision != entity.DecisionUnknown {
				t.Fatal("durable evidence mutated")
			}
		})
	}
}
func TestAttemptMalformedAdmissionMakesNoCalls(t *testing.T) {
	for _, change := range []func(*entity.ReminderBinding){func(v *entity.ReminderBinding) { v.Fence.AttemptID = uuid.Nil }, func(v *entity.ReminderBinding) { v.Fence.DeliveryID = uuid.Nil }, func(v *entity.ReminderBinding) { v.Fence.OwnerID = uuid.Nil }, func(v *entity.ReminderBinding) { v.ContestID = uuid.Nil }, func(v *entity.ReminderBinding) { v.RecipientID = uuid.Nil }, func(v *entity.ReminderBinding) { v.ReminderID = uuid.Nil }, func(v *entity.ReminderBinding) { v.Fence.Generation = 0 }, func(v *entity.ReminderBinding) { v.ScheduleRevision = 0 }, func(v *entity.ReminderBinding) { v.StartsAt = time.Time{} }, func(v *entity.ReminderBinding) { v.PredecessorID = v.Fence.AttemptID }, func(v *entity.ReminderBinding) { v.Channel = "bad" }, func(v *entity.ReminderBinding) { v.Kind = "bad" }} {
		b := binding()
		change(&b)
		_, err := NewAttemptRecovery(authorityDouble{}).Authorize(context.Background(), b, unknown(b))
		expectError(t, err, domain.ErrConflict)
	}
	b := binding()
	_, err := NewAttemptRecovery(authorityDouble{}).Authorize(context.Background(), b, unknown(binding()))
	expectError(t, err, domain.ErrConflict)
}
func TestAttemptGrantAndDecisionCorruption(t *testing.T) {
	changes := map[string]func(*entity.AttemptState){"missing_grant": func(s *entity.AttemptState) { s.Decision.Grant = nil }, "zero_grant": func(s *entity.AttemptState) { s.Decision.Grant.ID = uuid.Nil }, "start": func(s *entity.AttemptState) {
		s.Decision.Grant.StartsAt = s.Decision.Grant.StartsAt.Add(time.Nanosecond)
	}, "extended": func(s *entity.AttemptState) {
		s.Decision.Grant.NotAfter = s.Decision.Grant.NotAfter.Add(time.Nanosecond)
	}, "empty_window": func(s *entity.AttemptState) { s.Decision.Grant.NotAfter = s.Decision.Grant.AuthorizedAt }, "after_start": func(s *entity.AttemptState) { s.Decision.Grant.AuthorizedAt = s.Decision.Grant.StartsAt }, "before_trigger": func(s *entity.AttemptState) {
		s.Decision.Grant.AuthorizedAt = s.Decision.Grant.StartsAt.Add(-31 * time.Minute)
	}, "revision": func(s *entity.AttemptState) { s.Decision.Revision = 0 }, "observed": func(s *entity.AttemptState) { s.Decision.ObservedAt = time.Time{} }, "category": func(s *entity.AttemptState) { s.Decision.Category = "private unsupported" }, "class": func(s *entity.AttemptState) { s.Decision.Decision = "other" }, "grant_on_deferral": func(s *entity.AttemptState) { s.Decision.Decision = entity.DecisionDeferred }, "retry_on_grant": func(s *entity.AttemptState) { v := s.Decision.ObservedAt.Add(time.Second); s.Decision.RetryAfter = &v }}
	b := binding()
	for name, change := range changes {
		t.Run(name, func(t *testing.T) {
			next := granted(b, 1)
			change(&next)
			_, err := observe(t, b, next).Resolve(context.Background(), b, unknown(b), false)
			expectError(t, err, domain.ErrConflict)
		})
	}
}
func TestAttemptOutOfOrderAndImmutableDecisionHistory(t *testing.T) {
	b := binding()
	known := granted(b, 3)
	old := deferred(b, 2)
	got, err := observe(t, b, old).Resolve(context.Background(), b, known, false)
	if err != nil || !sameDecision(got.Decision, known.Decision) {
		t.Fatal("older deferral regressed grant")
	}
	for _, change := range []func(*entity.AttemptState){func(s *entity.AttemptState) { s.Decision.Grant.ID = uuid.New() }, func(s *entity.AttemptState) {
		s.Decision.Grant.NotAfter = s.Decision.Grant.NotAfter.Add(-time.Nanosecond)
	}, func(s *entity.AttemptState) { s.Decision.Revision++ }, func(s *entity.AttemptState) { s.Decision.ObservedAt = s.Decision.ObservedAt.Add(time.Nanosecond) }} {
		next := clone(known)
		change(&next)
		_, err := observe(t, b, next).Resolve(context.Background(), b, known, false)
		expectError(t, err, domain.ErrConflict)
	}
	next := clone(known)
	next.Decision.Decision = entity.DecisionDeferred
	next.Decision.Grant = nil
	next.Decision.Category = entity.ScheduleUnconfirmed
	_, err = observe(t, b, next).Resolve(context.Background(), b, known, false)
	expectError(t, err, domain.ErrConflict)
	_, err = observe(t, b, unknown(b)).Resolve(context.Background(), b, known, false)
	expectError(t, err, domain.ErrUnavailable)
	// A prior terminal grant cannot coexist with a later deferral either.
	_, err = observe(t, b, known).Resolve(context.Background(), b, deferred(b, 4), false)
	expectError(t, err, domain.ErrConflict)
}
func TestAttemptOutcomeRevisionIsIndependentAndReplayExact(t *testing.T) {
	b := binding()
	local := outcome(granted(b, 100), entity.RelayAccepted, 0)
	remote := clone(local)
	remote.Outcome.OutcomeRevision = 1
	remote.Outcome.ContestCommittedAt = local.Outcome.RecordedAt.Add(time.Second)
	r := NewAttemptRecovery(authorityDouble{report: func(_ context.Context, got entity.OutcomeEvidence) (entity.AttemptState, error) {
		if !sameOutcome(got, *local.Outcome) {
			t.Fatal("local evidence rewritten")
		}
		return clone(remote), nil
	}})
	got, err := r.Report(context.Background(), b, local, *local.Outcome)
	if err != nil || !sameOutcome(*got.Outcome, *remote.Outcome) {
		t.Fatalf("outcome revision compared to decision: %v", err)
	}
	replay, err := observe(t, b, remote).Resolve(context.Background(), b, got, false)
	if err != nil || !sameOutcome(*replay.Outcome, *got.Outcome) {
		t.Fatal("identical replay rejected")
	}
	for _, change := range []func(*entity.AttemptState){func(s *entity.AttemptState) { s.Outcome.ID = uuid.New() }, func(s *entity.AttemptState) { s.Outcome.GrantID = uuid.New() }, func(s *entity.AttemptState) { s.Outcome.Outcome = entity.Indeterminate }, func(s *entity.AttemptState) { s.Outcome.RecordedAt = s.Outcome.RecordedAt.Add(time.Nanosecond) }, func(s *entity.AttemptState) {
		s.Outcome.ContestCommittedAt = s.Outcome.ContestCommittedAt.Add(time.Nanosecond)
	}, func(s *entity.AttemptState) { s.Outcome.OutcomeRevision++ }} {
		next := clone(remote)
		change(&next)
		_, err := observe(t, b, next).Resolve(context.Background(), b, remote, false)
		expectError(t, err, domain.ErrConflict)
	}
}
func TestAttemptLostReportObservesWithoutResending(t *testing.T) {
	b := binding()
	local := outcome(granted(b, 2), entity.Indeterminate, 0)
	remote := clone(local)
	remote.Outcome.OutcomeRevision = 8
	remote.Outcome.ContestCommittedAt = local.Outcome.RecordedAt.Add(time.Second)
	reports, resolves := 0, 0
	r := NewAttemptRecovery(authorityDouble{report: func(context.Context, entity.OutcomeEvidence) (entity.AttemptState, error) {
		reports++
		return entity.AttemptState{}, domain.ErrUnavailable
	}, resolve: func(_ context.Context, got entity.ReminderBinding, seal bool) (entity.AttemptState, error) {
		resolves++
		if seal || !sameBinding(got, b) {
			t.Fatal("report recovery changed binding")
		}
		return remote, nil
	}})
	got, err := r.Report(context.Background(), b, local, *local.Outcome)
	if err != nil || got.Outcome.Outcome != entity.Indeterminate || reports != 1 || resolves != 1 {
		t.Fatalf("lost report recovery failed: %v", err)
	}
	// A successful lookup without stored outcome is not an ACK or resend permission.
	r.authority = authorityDouble{report: func(context.Context, entity.OutcomeEvidence) (entity.AttemptState, error) {
		return entity.AttemptState{}, domain.ErrUnavailable
	}, resolve: func(context.Context, entity.ReminderBinding, bool) (entity.AttemptState, error) {
		s := clone(remote)
		s.Outcome = nil
		return s, nil
	}}
	_, err = r.Report(context.Background(), b, local, *local.Outcome)
	expectError(t, err, domain.ErrUnavailable)
}
func TestAttemptReportRequiresDurableLocalEvidence(t *testing.T) {
	b := binding()
	g := granted(b, 1)
	local := outcome(g, entity.RelayAccepted, 0)
	r := NewAttemptRecovery(authorityDouble{})
	_, err := r.Report(context.Background(), b, g, *local.Outcome)
	expectError(t, err, domain.ErrConflict)
	changed := *local.Outcome
	changed.Outcome = entity.Indeterminate
	_, err = r.Report(context.Background(), b, local, changed)
	expectError(t, err, domain.ErrConflict)
	changed = *local.Outcome
	changed.OutcomeRevision = 1
	changed.ContestCommittedAt = changed.RecordedAt
	_, err = r.Report(context.Background(), b, local, changed)
	expectError(t, err, domain.ErrConflict)
}
func TestAttemptChannelOutcomeValidation(t *testing.T) {
	outcomes := []entity.Outcome{entity.NotStarted, entity.TransientNotAccepted, entity.PermanentNotAccepted, entity.RelayAccepted, entity.Indeterminate, entity.EffectCommitted, entity.EffectNotCommitted, "bad"}
	for _, channel := range []entity.Channel{entity.Email, entity.InApp} {
		for _, value := range outcomes {
			t.Run(string(channel)+"/"+string(value), func(t *testing.T) {
				b := binding()
				b.Channel = channel
				s := outcome(granted(b, 1), value, 1)
				_, err := observe(t, b, s).Resolve(context.Background(), b, unknown(b), false)
				if value.ValidFor(channel) {
					if err != nil {
						t.Fatal(err)
					}
				} else {
					expectError(t, err, domain.ErrConflict)
				}
			})
		}
	}
}
func TestAttemptCancellationDeadlinesAndSanitizedFailures(t *testing.T) {
	b := binding()
	ctx, cancel := context.WithCancel(context.Background())
	cancel()
	_, err := NewAttemptRecovery(authorityDouble{}).Authorize(ctx, b, unknown(b))
	expectError(t, err, context.Canceled)
	expired, stop := context.WithDeadline(context.Background(), time.Unix(1, 0))
	defer stop()
	_, err = NewAttemptRecovery(authorityDouble{}).Resolve(expired, b, unknown(b), true)
	expectError(t, err, context.DeadlineExceeded)
	ctx, cancel = context.WithCancel(context.Background())
	defer cancel()
	r := NewAttemptRecovery(authorityDouble{authorize: func(context.Context, entity.ReminderBinding) (entity.AttemptState, error) {
		cancel()
		return entity.AttemptState{}, context.Canceled
	}})
	_, err = r.Authorize(ctx, b, unknown(b))
	expectError(t, err, context.Canceled) // nil Resolve would panic on an extra call.
	for _, failure := range []error{domain.ErrForbidden, domain.ErrUnauthenticated, domain.ErrStaleFence, domain.ErrConflict, domain.ErrUnapproved} {
		r := NewAttemptRecovery(authorityDouble{authorize: func(context.Context, entity.ReminderBinding) (entity.AttemptState, error) {
			return entity.AttemptState{}, failure
		}})
		_, err = r.Authorize(context.Background(), b, unknown(b))
		expectError(t, err, failure)
	}
	r = NewAttemptRecovery(authorityDouble{resolve: func(context.Context, entity.ReminderBinding, bool) (entity.AttemptState, error) {
		return entity.AttemptState{}, errors.New("sensitive-marker")
	}})
	_, err = r.Resolve(context.Background(), b, unknown(b), false)
	expectError(t, err, domain.ErrUnavailable)
	if strings.Contains(err.Error(), "sensitive-marker") {
		t.Fatal("private error escaped")
	}
}
func TestAttemptConcurrentCallersDoNotShareMutableEvidence(t *testing.T) {
	b := binding()
	want := granted(b, 1)
	r := observe(t, b, want)
	var wait sync.WaitGroup
	for i := 0; i < 16; i++ {
		wait.Add(1)
		go func() {
			defer wait.Done()
			got, err := r.Resolve(context.Background(), b, unknown(b), false)
			if err != nil {
				t.Error(err)
				return
			}
			got.Decision.Grant.ID = uuid.Nil
		}()
	}
	wait.Wait()
	if want.Decision.Grant.ID == uuid.Nil {
		t.Fatal("shared evidence mutated")
	}
}
