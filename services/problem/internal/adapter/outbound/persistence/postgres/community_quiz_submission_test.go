package postgres

import (
	"context"
	"errors"
	"testing"
	"time"

	"github.com/DATA-DOG/go-sqlmock"
	"github.com/google/uuid"
	"go-judge-system/pkg/rbac"
	"go-judge-system/services/problem/internal/application/port/outbound"
	"go-judge-system/services/problem/internal/application/usecase/community"
	"go-judge-system/services/problem/internal/domain/reviewlifecycle"
)

type noAdmissionAccountRPC struct{ t *testing.T }

func (a noAdmissionAccountRPC) ObserveAccount(context.Context, outbound.ReviewAuthorityRequest) (outbound.ReviewAccountObservation, error) {
	a.t.Fatal("owner RPC ran before primary recovery")
	return outbound.ReviewAccountObservation{}, reviewlifecycle.ErrUnavailable
}

func TestCommunityQuizAdmissionsUsesOwningRecoveryBeforeRPC(t *testing.T) {
	if _, err := NewCommunityQuizAdmissions(nil); err == nil {
		t.Fatal("nil owning pool accepted")
	}
	primary, mock, err := sqlmock.New()
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { _ = primary.Close() })
	adapter, err := NewCommunityQuizAdmissions(primary)
	if err != nil {
		t.Fatal(err)
	}
	actor := community.Actor{ID: uuid.NewString(), Role: rbac.RoleUser}
	in := community.QuizSubmissionInput{CommandID: uuid.NewString(), RequestID: uuid.NewString(), AdmissionID: uuid.NewString(), ReviewID: uuid.NewString(), QuizID: uuid.NewString(), RevisionID: uuid.NewString()}
	mock.ExpectQuery(`SELECT id::text FROM public.review_contents WHERE quiz_id=\$1 AND author_id=\$2 AND kind='quiz'`).
		WithArgs(in.QuizID, actor.ID).WillReturnError(errors.New("PRIVATE DATABASE DETAILS"))
	u := community.NewQuizSubmission(adapter, noAdmissionAccountRPC{t}, nil, "community-eligibility-v1", 5*time.Second, time.Now)
	got, err := u.Submit(context.Background(), actor, in)
	if !errors.Is(err, reviewlifecycle.ErrUnavailable) || got.ID != "" {
		t.Fatal("owning outage was not sanitized", got, err)
	}
	if err := mock.ExpectationsWereMet(); err != nil {
		t.Fatal(err)
	}
}
