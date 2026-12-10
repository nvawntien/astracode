package postgres

import (
	"context"
	"database/sql"

	"go-judge-system/services/problem/internal/application/port/outbound"
	"go-judge-system/services/problem/internal/domain/reviewlifecycle"
)

// ReviewTestcaseReferences is the cutover replacement for the cleanup command's
// reference reader. All frozen datasets are retained, including old cycles,
// deleted content and uncertain attempts. No current-cycle/visibility filter is
// safe here. Composition and migration promotion remain separately gated.
type ReviewTestcaseReferences struct{ primary *sql.DB }

var _ outbound.TestCaseObjectReferences = (*ReviewTestcaseReferences)(nil)

func NewReviewTestcaseReferences(primary *sql.DB) (*ReviewTestcaseReferences, error) {
	if primary == nil {
		return nil, reviewlifecycle.ErrInvalid
	}
	return &ReviewTestcaseReferences{primary: primary}, nil
}

const reviewArtifactReferences = `SELECT zip_object_key FROM public.test_cases UNION SELECT object_key FROM public.problem_testcase_revisions`

func (r *ReviewTestcaseReferences) ListAllZipObjectKeys(ctx context.Context) ([]string, error) {
	ctx, cancel := context.WithTimeout(ctx, reviewUnitBudget)
	defer cancel()
	if r == nil || r.primary == nil {
		return nil, reviewlifecycle.ErrInvalid
	}
	rows, err := r.primary.QueryContext(ctx, reviewArtifactReferences)
	if err != nil {
		return nil, reviewUnitError(ctx, err)
	}
	defer rows.Close()
	keys := make([]string, 0)
	for rows.Next() {
		var key string
		if err = rows.Scan(&key); err != nil {
			return nil, reviewUnitError(ctx, err)
		}
		if key == "" {
			return nil, reviewlifecycle.ErrUnavailable
		}
		keys = append(keys, key)
	}
	if err = rows.Err(); err != nil {
		return nil, reviewUnitError(ctx, err)
	}
	if err = ctx.Err(); err != nil {
		return nil, err
	}
	return keys, nil
}
