package application

import (
	"context"
	"math"
	"reflect"
	"time"

	"go-judge-system/services/contest/internal/domain"
)

type ResultsTx interface {
	AdmissionTx
	Admissions() ([]domain.Admission, error)
	Participants() ([]string, error)
	Projections() ([]domain.StandingSubmission, error)
	Projection(int64) (*domain.StandingSubmission, error)
	SaveProjection(domain.StandingSubmission) error
	ReceivedFact(string) (*domain.JudgedFact, error)
	SaveFact(domain.JudgedFact) error
	SaveCorrection(domain.JudgedFact) error
	ResultState() (domain.ResultState, error)
	SaveResultState(domain.ResultState) error
	SaveReconciliation(string, domain.ReconciledOperation) error
	PublishFinalization(domain.FinalizationPublication) error
}

type SubmissionReconciler interface {
	Reconcile(context.Context, string, []domain.Admission) (domain.ReconciliationBatch, error)
}

type Results struct {
	store       Store
	newID       NewID
	submissions SubmissionReconciler
}

func NewResults(store Store, newID NewID, submissions SubmissionReconciler) *Results {
	return &Results{store, newID, submissions}
}

// Apply atomically records a decoded fact and its projection or post-finalization
// correction. The Kafka adapter must validate source/envelope before calling it.
func (r *Results) Apply(ctx context.Context, fact domain.JudgedFact) error {
	if !domain.IsCanonicalUUID(fact.ID) || !validAdmissionBinding(fact.Binding) {
		return ErrInvalid
	}
	fact.Submission.AdmittedAt = fact.Submission.AdmittedAt.UTC()
	err := r.store.Transact(ctx, fact.Binding.ContestID, func(base Tx) error {
		tx, ok := base.(ResultsTx)
		if !ok {
			return ErrUnavailable
		}
		old, err := tx.ReceivedFact(fact.ID)
		if err != nil {
			return err
		}
		if old != nil {
			if !reflect.DeepEqual(*old, fact) {
				return ErrConflict
			}
			return nil
		}
		admission, err := tx.Admission(fact.Binding.OperationID)
		if err != nil {
			return err
		}
		if admission == nil || admission.Binding != fact.Binding || !matchesAdmitted(*admission, fact.Submission) {
			return ErrConflict
		}
		current, err := tx.Projection(fact.Submission.SubmissionID)
		if err != nil {
			return err
		}
		next, changed, err := domain.ReconcileStandingAttempt(current, fact.Submission)
		if err != nil {
			return ErrConflict
		}
		state, err := tx.ResultState()
		if err != nil {
			return err
		}
		if changed {
			if state.Finalized {
				if err := tx.SaveCorrection(fact); err != nil {
					return err
				}
			} else {
				if state.Revision == math.MaxInt64 {
					return ErrUnavailable
				}
				if err := tx.SaveProjection(next); err != nil {
					return err
				}
				state.Revision++
				if err := tx.SaveResultState(state); err != nil {
					return err
				}
			}
		}
		return tx.SaveFact(fact)
	})
	if err != nil {
		return coreError(err)
	}
	return nil
}

func matchesAdmitted(a domain.Admission, s domain.StandingSubmission) bool {
	return a.Binding.SubmissionID == s.SubmissionID && a.Binding.ProblemID == s.ProblemID && a.Binding.UserID == s.UserID && a.AdmittedAt.Equal(s.AdmittedAt)
}

// Finalize makes no RPC while holding Contest locks. A revision fence rejects
// projection changes during reconciliation. Unresolved operations never finalize.
func (r *Results) Finalize(ctx context.Context, id string) (domain.ResultState, error) {
	if !domain.IsCanonicalUUID(id) {
		return domain.ResultState{}, ErrInvalid
	}
	ctx, cancel := context.WithTimeout(ctx, 30*time.Second)
	defer cancel()
	var admissions []domain.Admission
	var captured domain.ResultState
	err := r.store.Transact(ctx, id, func(base Tx) error {
		tx, ok := base.(ResultsTx)
		if !ok {
			return ErrUnavailable
		}
		state, err := tx.ResultState()
		if err != nil {
			return err
		}
		captured = state
		if state.Finalized {
			return nil
		}
		contest, err := tx.Contest()
		if err != nil {
			return err
		}
		if contest == nil || contest.CurrentRevision == 0 {
			return ErrConflict
		}
		schedule, err := tx.Schedule(contest.CurrentRevision)
		if err != nil {
			return err
		}
		if schedule == nil {
			return ErrUnavailable
		}
		now, err := tx.Now()
		if err != nil {
			return err
		}
		if now.Before(schedule.EndsAt) {
			return ErrConflict
		}
		admissions, err = tx.Admissions()
		return err
	})
	if err != nil {
		return domain.ResultState{}, coreError(err)
	}
	if captured.Finalized {
		return captured, nil
	}
	batch, sourceSnapshots, sourceForOperation, err := r.reconciliation(ctx, id, admissions)
	if err != nil {
		return domain.ResultState{}, err
	}
	if !batch.Complete || !domain.IsCanonicalUUID(batch.SnapshotID) || len(batch.Operations) != len(admissions) {
		return domain.ResultState{}, ErrUnavailable
	}
	byOperation := make(map[string]domain.ReconciledOperation, len(batch.Operations))
	for _, op := range batch.Operations {
		if _, duplicate := byOperation[op.Binding.OperationID]; duplicate {
			return domain.ResultState{}, ErrConflict
		}
		byOperation[op.Binding.OperationID] = op
	}
	unresolved := false
	allAborted := true
	for _, a := range admissions {
		op, ok := byOperation[a.Binding.OperationID]
		if !ok || op.Binding != a.Binding {
			return domain.ResultState{}, ErrConflict
		}
		switch op.Status {
		case "COMMITTED":
			allAborted = false
			if op.Submission == nil || !matchesAdmitted(a, *op.Submission) {
				return domain.ResultState{}, ErrConflict
			}
			if op.Submission.Verdict == "" {
				unresolved = true
			}
		case "ABORTED":
			if op.Submission != nil || !domain.IsCanonicalUUID(op.FenceID) {
				return domain.ResultState{}, ErrUnavailable
			}
		default:
			unresolved = true
		}
	}
	// A closed set containing only immutable fenced ABORTED operations has no
	// current attempt that can change. Its collected proofs establish local closure.
	if allAborted && !unresolved {
		batch.FinalizationID = batch.SnapshotID
	}
	if unresolved || !domain.IsCanonicalUUID(batch.FinalizationID) {
		if err := r.refreshReconciled(ctx, id, captured.Revision, byOperation); err != nil {
			return domain.ResultState{}, err
		}
		return domain.ResultState{}, ErrUnavailable
	}
	var result domain.ResultState
	err = r.store.Transact(ctx, id, func(base Tx) error {
		tx, ok := base.(ResultsTx)
		if !ok {
			return ErrUnavailable
		}
		state, err := tx.ResultState()
		if err != nil {
			return err
		}
		if state.Finalized {
			result = state
			return nil
		}
		if state.Revision != captured.Revision || state.Revision == math.MaxInt64 {
			return ErrConflict
		}
		currentAdmissions, err := tx.Admissions()
		if err != nil {
			return err
		}
		if !reflect.DeepEqual(currentAdmissions, admissions) {
			return ErrConflict
		}
		contest, err := tx.Contest()
		if err != nil {
			return err
		}
		if contest == nil {
			return ErrConflict
		}
		schedule, err := tx.Schedule(contest.CurrentRevision)
		if err != nil {
			return err
		}
		if schedule == nil {
			return ErrUnavailable
		}
		now, err := tx.Now()
		if err != nil {
			return err
		}
		if now.Before(schedule.EndsAt) {
			return ErrConflict
		}
		participants, err := tx.Participants()
		if err != nil {
			return err
		}
		var snapshots []domain.StandingSubmission
		for _, a := range admissions {
			op := byOperation[a.Binding.OperationID]
			old, err := tx.Projection(a.Binding.SubmissionID)
			if err != nil {
				return err
			}
			if op.Status == "ABORTED" {
				if old != nil {
					return ErrConflict
				}
			} else {
				if old != nil && old.AttemptRevision > op.Submission.AttemptRevision {
					return ErrConflict
				}
				next, _, err := domain.ReconcileStandingAttempt(old, *op.Submission)
				if err != nil {
					return ErrConflict
				}
				if err := tx.SaveProjection(next); err != nil {
					return err
				}
				snapshots = append(snapshots, next)
			}
			if err := tx.SaveReconciliation(sourceForOperation[a.Binding.OperationID], op); err != nil {
				return err
			}
		}
		rows, err := domain.CalculateStandings(domain.StandingsInput{StartsAt: schedule.StartsAt, EndsAt: schedule.EndsAt, ProblemIDs: schedule.ProblemIDs, Participants: participants, Submissions: snapshots})
		if err != nil {
			return ErrConflict
		}
		state.Revision++
		state.Rows = rows
		state.Finalized = true
		state.SnapshotID = batch.SnapshotID
		state.FinalizationID = batch.FinalizationID
		state.SourceSnapshotIDs = sourceSnapshots
		state.FinalizedAt = now.UTC()
		for _, target := range []*string{&state.RatingInputID, &state.FactID, &state.PublicationID} {
			value, err := r.newID()
			if err != nil || !domain.IsCanonicalUUID(value) {
				return ErrUnavailable
			}
			*target = value
		}
		if err := tx.SaveResultState(state); err != nil {
			return err
		}
		if err := tx.PublishFinalization(domain.FinalizationPublication{ContestID: id, State: state}); err != nil {
			return err
		}
		result = state
		return ctx.Err()
	})
	if err != nil {
		return domain.ResultState{}, coreError(err)
	}
	return result, nil
}

// Each request is bounded to Codex8's100-operation owning snapshot contract.
func (r *Results) reconciliation(ctx context.Context, id string, admissions []domain.Admission) (domain.ReconciliationBatch, []string, map[string]string, error) {
	snapshot, err := r.newID()
	if err != nil || !domain.IsCanonicalUUID(snapshot) {
		return domain.ReconciliationBatch{}, nil, nil, ErrUnavailable
	}
	result := domain.ReconciliationBatch{SnapshotID: snapshot, Complete: true}
	if len(admissions) == 0 {
		result.FinalizationID = snapshot
	}
	finalityConsistent := true
	finalityID := ""
	sources := []string{}
	byOperation := make(map[string]string)
	if len(admissions) > 0 && r.submissions == nil {
		return result, nil, nil, ErrUnavailable
	}
	for first := 0; first < len(admissions); first += 100 {
		last := min(first+100, len(admissions))
		callCtx, cancel := context.WithTimeout(ctx, 2*time.Second)
		batch, err := r.submissions.Reconcile(callCtx, id, admissions[first:last])
		cancel()
		if err != nil || !batch.Complete || !domain.IsCanonicalUUID(batch.SnapshotID) || len(batch.Operations) != last-first {
			return result, nil, nil, ErrUnavailable
		}
		if !domain.IsCanonicalUUID(batch.FinalizationID) {
			finalityConsistent = false
		} else if finalityID == "" {
			finalityID = batch.FinalizationID
		} else if finalityID != batch.FinalizationID {
			finalityConsistent = false
		}
		expected := make(map[string]domain.AdmissionBinding, last-first)
		for _, a := range admissions[first:last] {
			expected[a.Binding.OperationID] = a.Binding
		}
		for _, op := range batch.Operations {
			binding, ok := expected[op.Binding.OperationID]
			if !ok || binding != op.Binding {
				return result, nil, nil, ErrConflict
			}
			delete(expected, op.Binding.OperationID)
			byOperation[op.Binding.OperationID] = batch.SnapshotID
		}
		sources = append(sources, batch.SnapshotID)
		result.Operations = append(result.Operations, batch.Operations...)
	}
	if len(admissions) > 0 && finalityConsistent {
		result.FinalizationID = finalityID
	}
	return result, sources, byOperation, nil
}

// A current pending rejudge must remove an older solve even while other
// operations keep finalization pending. Remote snapshots never create events.
func (r *Results) refreshReconciled(ctx context.Context, id string, revision int64, operations map[string]domain.ReconciledOperation) error {
	err := r.store.Transact(ctx, id, func(base Tx) error {
		tx, ok := base.(ResultsTx)
		if !ok {
			return ErrUnavailable
		}
		state, err := tx.ResultState()
		if err != nil {
			return err
		}
		if state.Finalized {
			return nil
		}
		if state.Revision != revision || state.Revision == math.MaxInt64 {
			return ErrConflict
		}
		changedAny := false
		for _, op := range operations {
			if op.Status != "COMMITTED" || op.Submission == nil {
				continue
			}
			old, err := tx.Projection(op.Binding.SubmissionID)
			if err != nil {
				return err
			}
			if old != nil && old.AttemptRevision > op.Submission.AttemptRevision {
				return ErrConflict
			}
			next, changed, err := domain.ReconcileStandingAttempt(old, *op.Submission)
			if err != nil {
				return ErrConflict
			}
			if changed {
				if err := tx.SaveProjection(next); err != nil {
					return err
				}
				changedAny = true
			}
		}
		if changedAny {
			state.Revision++
			return tx.SaveResultState(state)
		}
		return nil
	})
	if err != nil {
		return coreError(err)
	}
	return nil
}
