package digest

import (
	"bytes"
	"slices"

	"github.com/google/uuid"

	"go-judge-system/services/notification/internal/domain"
	"go-judge-system/services/notification/internal/domain/entity"
)

const (
	maxExactCount = 1<<53 - 1
	maxPages      = 100
	maxPageSize   = 100
)

func (f *Fanout) prepareCounts(run Run, frozen *entity.CountsSnapshot) (entity.CountsSnapshot, error) {
	window := run.Window()
	request := dailyID(window.Date, "counts")
	if frozen != nil {
		return *frozen, validateCounts(window, request, *frozen)
	}
	if err := run.Admit(); err != nil {
		return entity.CountsSnapshot{}, err
	}
	counts, err := f.counts.Snapshot(run.Context(), request, window.DueAt.UTC())
	if err != nil {
		return entity.CountsSnapshot{}, err
	}
	if err := validateCounts(window, request, counts); err != nil {
		return entity.CountsSnapshot{}, err
	}
	if err := run.Admit(); err != nil {
		return entity.CountsSnapshot{}, err
	}
	if !run.clock.Now().Before(counts.ExpiresAt) {
		return entity.CountsSnapshot{}, domain.ErrUnavailable
	}
	return counts, f.store.FreezeCounts(run, counts)
}

func validateCounts(window Window, request uuid.UUID, counts entity.CountsSnapshot) error {
	if counts.ID == uuid.Nil || counts.RequestID != request || !counts.DueAt.Equal(window.DueAt) ||
		!counts.ExpiresAt.After(window.DueAt) || counts.Problems < 0 || counts.Quizzes < 0 ||
		counts.Problems > maxExactCount || counts.Quizzes > maxExactCount {
		return domain.ErrConflict
	}
	return nil
}

func (f *Fanout) prepareDirectory(run Run, counts entity.CountsSnapshot, frozen *DirectorySnapshot) (DirectorySnapshot, error) {
	window := run.Window()
	request := dailyID(window.Date, "directory")
	if frozen != nil {
		if frozen.SnapshotID == uuid.Nil || frozen.RequestID != request || !frozen.DueAt.Equal(window.DueAt) ||
			!frozen.ExpiresAt.After(window.DueAt) || len(frozen.Recipients) > maxPages*maxPageSize {
			return DirectorySnapshot{}, domain.ErrConflict
		}
		for i, recipient := range frozen.Recipients {
			if recipient == uuid.Nil || (i > 0 && compareRecipients(frozen.Recipients[i-1], recipient) >= 0) {
				return DirectorySnapshot{}, domain.ErrConflict
			}
		}
		if len(frozen.Recipients) == 0 {
			return *frozen, nil
		}
		now := run.clock.Now()
		if !now.Before(counts.ExpiresAt) || !now.Before(frozen.ExpiresAt) {
			return DirectorySnapshot{}, domain.ErrUnavailable
		}
		return *frozen, nil
	}
	snapshot, err := f.collectDirectory(run, request, counts)
	if err != nil {
		return DirectorySnapshot{}, err
	}
	if err := run.Admit(); err != nil {
		return DirectorySnapshot{}, err
	}
	now := run.clock.Now()
	if !now.Before(counts.ExpiresAt) || !now.Before(snapshot.ExpiresAt) {
		return DirectorySnapshot{}, domain.ErrUnavailable
	}
	return snapshot, f.store.FreezeDirectory(run, counts.ID, snapshot)
}

func (f *Fanout) collectDirectory(run Run, request uuid.UUID, counts entity.CountsSnapshot) (DirectorySnapshot, error) {
	due := run.Window().DueAt.UTC()
	snapshot := DirectorySnapshot{RequestID: request, DueAt: due}
	recipients := make(map[uuid.UUID]struct{})
	seenTokens := make(map[string]struct{})
	var token string
	for pageNumber := range maxPages {
		if err := run.Admit(); err != nil {
			return DirectorySnapshot{}, err
		}
		now := run.clock.Now()
		if !now.Before(counts.ExpiresAt) || (pageNumber > 0 && !now.Before(snapshot.ExpiresAt)) {
			return DirectorySnapshot{}, domain.ErrUnavailable
		}
		page, err := f.directory.ListSnapshot(run.Context(), request, snapshot.SnapshotID, due, token)
		if err != nil {
			return DirectorySnapshot{}, err
		}
		if page.SnapshotID == uuid.Nil || page.RequestID != request || !page.DueAt.Equal(due) ||
			len(page.Recipients) > maxPageSize || page.Complete != (page.NextToken == "") {
			return DirectorySnapshot{}, domain.ErrConflict
		}
		if !run.clock.Now().Before(page.ExpiresAt) {
			return DirectorySnapshot{}, domain.ErrUnavailable
		}
		if pageNumber == 0 {
			snapshot.SnapshotID, snapshot.ExpiresAt = page.SnapshotID, page.ExpiresAt
		} else if page.SnapshotID != snapshot.SnapshotID || !page.ExpiresAt.Equal(snapshot.ExpiresAt) {
			return DirectorySnapshot{}, domain.ErrConflict
		}
		for _, recipient := range page.Recipients {
			if recipient == uuid.Nil {
				return DirectorySnapshot{}, domain.ErrConflict
			}
			if _, exists := recipients[recipient]; !exists {
				recipients[recipient] = struct{}{}
				snapshot.Recipients = append(snapshot.Recipients, recipient)
			}
		}
		if page.Complete {
			slices.SortFunc(snapshot.Recipients, compareRecipients)
			return snapshot, nil
		}
		if _, repeated := seenTokens[page.NextToken]; repeated {
			return DirectorySnapshot{}, domain.ErrConflict
		}
		token = page.NextToken
		seenTokens[token] = struct{}{}
	}
	return DirectorySnapshot{}, domain.ErrUnavailable
}

func compareRecipients(a, b uuid.UUID) int { return bytes.Compare(a[:], b[:]) }
