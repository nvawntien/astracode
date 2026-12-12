package community

import (
	"context"
	"errors"
	"testing"
	"time"

	"github.com/google/uuid"
	"go-judge-system/services/problem/internal/domain/reviewlifecycle"
)

type draftSaveFunc func(context.Context, string, string, string, reviewlifecycle.QuizRevision) error

func (f draftSaveFunc) Save(ctx context.Context, author, quiz, expected string, revision reviewlifecycle.QuizRevision) error {
	return f(ctx, author, quiz, expected, revision)
}

type precheckFunc func(context.Context, Actor, QuizSubmissionInput, QuizPrecheckCommand) (reviewlifecycle.Outcome, error)

func (f precheckFunc) Complete(ctx context.Context, actor Actor, in QuizSubmissionInput, command QuizPrecheckCommand) (reviewlifecycle.Outcome, error) {
	return f(ctx, actor, in, command)
}

func TestQuizAuthoringSaveUsesImmutableDraftAndVerifiedAuthor(t *testing.T) {
	actor, in, _, _, _, _ := submissionFixture(t)
	draft := QuizDraftInput{QuizID: in.QuizID, ContentID: uuid.NewString(), RevisionID: in.RevisionID, RevisionNumber: 1, Question: "  Question  ", Options: []string{"A", "B", "C", "D"}, CorrectOption: 2, Explanation: "PRIVATE explanation"}
	saves := 0
	store := draftSaveFunc(func(_ context.Context, author, quiz, expected string, revision reviewlifecycle.QuizRevision) error {
		saves++
		if author != actor.ID || quiz != in.QuizID || expected != "" || revision.Question() != "Question" || revision.ContentID() != draft.ContentID || revision.CorrectOption() != 2 {
			t.Fatal("canonical draft or verified author lost")
		}
		return nil
	})
	u := NewQuizAuthoring(store, nil, nil)
	result, err := u.SaveDraft(context.Background(), actor, draft)
	if err != nil || result.QuizID != in.QuizID || result.RevisionID != in.RevisionID || saves != 1 {
		t.Fatal(result, err)
	}
	draft.CorrectOption = 0
	if _, err = u.SaveDraft(context.Background(), actor, draft); !errors.Is(err, reviewlifecycle.ErrInvalid) || saves != 1 {
		t.Fatal("invalid payload reached store", err)
	}
}

func TestQuizAuthoringWaitsForPrecheckAndRetriesWithoutNewAdmission(t *testing.T) {
	actor, in, store, accounts, solves, now := submissionFixture(t)
	command := QuizPrecheckCommand{CommandID: uuid.NewString(), ID: uuid.NewString(), AttemptID: uuid.NewString()}
	submission := NewQuizSubmission(store, accounts, solves, "community-eligibility-v1", 5*time.Second, func() time.Time { return now })
	if _, err := NewQuizAuthoring(nil, submission, nil).SubmitReview(context.Background(), actor, in, command); !errors.Is(err, reviewlifecycle.ErrUnavailable) || store.finds != 0 {
		t.Fatal("missing precheck admitted content", err)
	}
	calls := 0
	precheck := precheckFunc(func(_ context.Context, a Actor, got QuizSubmissionInput, ids QuizPrecheckCommand) (reviewlifecycle.Outcome, error) {
		calls++
		if !store.committed || a != actor || got != in || ids != command {
			t.Fatal("precheck before admission or changed input")
		}
		if calls == 1 {
			return reviewlifecycle.Outcome{}, reviewlifecycle.ErrCommitUncertain
		}
		return reviewlifecycle.Outcome{ID: command.ID}, nil
	})
	u := NewQuizAuthoring(nil, submission, precheck)
	result, err := u.SubmitReview(context.Background(), actor, in, command)
	if !errors.Is(err, reviewlifecycle.ErrCommitUncertain) || result.ID != "" {
		t.Fatal("precheck uncertainty became success", result, err)
	}
	submission.accounts, submission.solves = nil, nil
	result, err = u.SubmitReview(context.Background(), actor, in, command)
	if err != nil || result.ID != in.ReviewID || store.writes != 1 || store.previews != 1 || calls != 2 {
		t.Fatal("retry replaced admission or did not complete precheck", result, err)
	}
	command.CommandID = in.CommandID
	if _, err = u.SubmitReview(context.Background(), actor, in, command); !errors.Is(err, reviewlifecycle.ErrInvalid) || store.finds != 2 {
		t.Fatal("same submit/precheck command accepted", err)
	}
}

func TestQuizAuthoringCanceledDraftCommitReturnsNoSuccess(t *testing.T) {
	actor, in, _, _, _, _ := submissionFixture(t)
	ctx, cancel := context.WithCancel(context.Background())
	defer cancel()
	u := NewQuizAuthoring(draftSaveFunc(func(context.Context, string, string, string, reviewlifecycle.QuizRevision) error {
		cancel()
		return nil
	}), nil, nil)
	result, err := u.SaveDraft(ctx, actor, QuizDraftInput{QuizID: in.QuizID, ContentID: uuid.NewString(), RevisionID: in.RevisionID, RevisionNumber: 1, Question: "Question", Options: []string{"A", "B", "C", "D"}, CorrectOption: 1, Explanation: "Explanation"})
	if !errors.Is(err, reviewlifecycle.ErrCommitUncertain) || result != (QuizDraftResult{}) {
		t.Fatal("canceled commit reported success", result, err)
	}
}
