package postgres

import (
	"context"
	"errors"
	"reflect"
	"regexp"
	"testing"

	"github.com/DATA-DOG/go-sqlmock"
	"go-judge-system/services/problem/internal/domain/reviewlifecycle"
)

func TestReviewArtifactRetentionIncludesFrozenHistory(t *testing.T) {
	db, m, err := sqlmock.New()
	if err != nil {
		t.Fatal(err)
	}
	defer db.Close()
	r, err := NewReviewTestcaseReferences(db)
	if err != nil {
		t.Fatal(err)
	}
	// A single owning statement includes current and historical dataset objects,
	// even when the current pointer no longer references the historical revision.
	want := []string{"problems/1/testcases/v2.zip", "problems/1/testcases/v1.zip"}
	m.ExpectQuery(regexp.QuoteMeta(reviewArtifactReferences)).WillReturnRows(sqlmock.NewRows([]string{"key"}).AddRow(want[0]).AddRow(want[1]))
	got, err := r.ListAllZipObjectKeys(context.Background())
	if err != nil || !reflect.DeepEqual(got, want) {
		t.Fatalf("lost frozen reference: %v", err)
	}
	if err := m.ExpectationsWereMet(); err != nil {
		t.Fatal(err)
	}
}

func TestReviewArtifactRetentionNeverFallsBackOnMissingSchema(t *testing.T) {
	db, m, err := sqlmock.New()
	if err != nil {
		t.Fatal(err)
	}
	defer db.Close()
	r, _ := NewReviewTestcaseReferences(db)
	m.ExpectQuery(regexp.QuoteMeta(reviewArtifactReferences)).WillReturnError(errors.New("private missing lifecycle schema"))
	if keys, err := r.ListAllZipObjectKeys(context.Background()); err != reviewlifecycle.ErrUnavailable || keys != nil {
		t.Fatalf("unsafe partial reference set: %v", err)
	}
	m.ExpectQuery(regexp.QuoteMeta(reviewArtifactReferences)).WillReturnRows(sqlmock.NewRows([]string{"key"}).AddRow("current").AddRow("old").RowError(1, errors.New("private interrupted read")))
	if keys, err := r.ListAllZipObjectKeys(context.Background()); err != reviewlifecycle.ErrUnavailable || keys != nil {
		t.Fatalf("unsafe interrupted reference set: %v", err)
	}
	if err := m.ExpectationsWereMet(); err != nil {
		t.Fatal(err)
	}
}
