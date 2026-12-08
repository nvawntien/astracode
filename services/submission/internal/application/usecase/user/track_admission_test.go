package user

import (
	"context"
	"errors"
	"go.uber.org/zap"
	"testing"

	"go-judge-system/pkg/auth"
	"go-judge-system/pkg/contenttrack"
	"go-judge-system/pkg/rbac"
	"go-judge-system/services/submission/internal/application/dto"
	"go-judge-system/services/submission/internal/domain"
)

func TestPremiumAdmissionHasNoExecutionOrDurableEffects(t *testing.T) {
	for _, role := range []rbac.Role{rbac.RoleUser, rbac.RoleModerator, rbac.RoleAdmin} {
		for _, track := range []contenttrack.Track{contenttrack.BeyondLeetcode, "", "system-design"} {
			reader := validProblemReader(42)
			reader.problem.Track = track
			claims := auth.Claims{UserID: "synthetic-owner", Role: role}
			repo := &fakeSubmissionRepository{}
			tx := &fakeTransactionManager{}
			publisher := &fakeJudgePublisher{}
			// Nil attempts prove admission never reaches attempt persistence either.
			submit := NewCreateSubmissionUseCase(repo, tx, publisher, fakeAttemptIDGenerator{}, reader, &fakeSubmissionCooldown{}, zap.NewNop())
			_, err := submit.Execute(context.Background(), claims, dto.CreateSubmissionRequest{ProblemID: 42, Language: "GO", SourceCode: "synthetic source"})
			want := domain.ErrProblemNotFound
			if track != contenttrack.BeyondLeetcode {
				want = domain.ErrProblemServiceUnavailable
			}
			if !errors.Is(err, want) {
				t.Fatalf("submit role=%s track=%q: %v", role, track, err)
			}
			if repo.createCalls != 0 || tx.called || tx.committedSubmission != nil || tx.committedOutbox {
				t.Fatal("denial entered durable transaction")
			}
			runner := &stubJudgeRunner{}
			run := NewRunCodeUseCase(reader, runner, dto.RunCodeLimits{})
			_, err = run.Execute(context.Background(), claims, validRunRequest([]dto.RunTestCaseInput{{ID: "custom", Kind: "custom", Stdin: "1"}}))
			if !errors.Is(err, want) || runner.calls != 0 {
				t.Fatalf("run role=%s track=%q: error=%v calls=%d", role, track, err, runner.calls)
			}
		}
	}
}
