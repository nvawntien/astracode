package postgres

import (
	"context"
	"errors"
	"regexp"
	"testing"
	"time"

	"github.com/DATA-DOG/go-sqlmock"
	"github.com/google/uuid"
	"go-judge-system/pkg/rbac"
	"go-judge-system/services/problem/internal/application/port/outbound"
	"go-judge-system/services/problem/internal/application/usecase/community"
	"go-judge-system/services/problem/internal/domain"
	"go-judge-system/services/problem/internal/domain/reviewlifecycle"
)

type noAdmissionAccountRPC struct{ t *testing.T }

func (a noAdmissionAccountRPC) ObserveAccount(context.Context, outbound.ReviewAuthorityRequest) (outbound.ReviewAccountObservation, error) {
	a.t.Fatal("owner RPC ran before primary recovery")
	return outbound.ReviewAccountObservation{}, reviewlifecycle.ErrUnavailable
}

func TestCommunityQuizPrecheckRequiresCanonicalAuthorAndRevision(t *testing.T) {
	for _, mode := range []string{"foreign author", "changed revision", "changed quiz"} {
		t.Run(mode, func(t *testing.T) {
			primary, mock, err := sqlmock.New()
			if err != nil {
				t.Fatal(err)
			}
			t.Cleanup(func() { _ = primary.Close() })
			adapter, err := NewCommunityQuizAdmissions(primary)
			if err != nil {
				t.Fatal(err)
			}
			actor := community.Actor{ID: lookupAuthorID, Role: rbac.RoleUser}
			in := community.QuizSubmissionInput{ReviewID: lookupReviewID, RevisionID: lookupRevisionID, QuizID: lookupQuizID}
			want := reviewlifecycle.ErrConflict
			switch mode {
			case "foreign author":
				actor.ID = uuid.NewString()
				want = domain.ErrPermissionDenied
			case "changed revision":
				in.RevisionID = uuid.NewString()
			case "changed quiz":
				in.QuizID = uuid.NewString()
			}
			mock.ExpectQuery(regexp.QuoteMeta(communityReviewLookupSQL)).WithArgs(lookupReviewID).
				WillReturnRows(sqlmock.NewRows(lookupColumns).AddRow(lookupQuizValues()...))
			got, err := adapter.Complete(context.Background(), actor, in, community.QuizPrecheckCommand{CommandID: uuid.NewString(), ID: uuid.NewString(), AttemptID: uuid.NewString()})
			if !errors.Is(err, want) || got.ID != "" {
				t.Fatal("foreign precheck reached owning writer", got, err)
			}
			if err := mock.ExpectationsWereMet(); err != nil {
				t.Fatal(err)
			}
		})
	}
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
