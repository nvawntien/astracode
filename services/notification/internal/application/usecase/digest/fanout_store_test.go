package digest_test

import (
	"context"
	"slices"
	"sync"

	"github.com/google/uuid"

	"go-judge-system/services/notification/internal/application/usecase/digest"
	"go-judge-system/services/notification/internal/domain"
	"go-judge-system/services/notification/internal/domain/entity"
)

type storedNotice struct {
	effect entity.Effect
	commit digest.RecipientCommit
}

// memoryBatchStore models atomic writes and primary resolution for unit tests.
type memoryBatchStore struct {
	mu           sync.Mutex
	clock        entity.Clock
	batches      map[string]digest.BatchEvidence
	notices      map[digest.RecipientKey]storedNotice
	versions     map[uuid.UUID]int
	resolving    map[digest.RecipientKey]bool
	lostReply    map[digest.RecipientKey]bool // value indicates whether the write committed
	attempted    []entity.Effect
	beforeCommit func(digest.Run, digest.RecipientKey) error
}

func newBatchStore(clock entity.Clock) *memoryBatchStore {
	return &memoryBatchStore{
		clock: clock, batches: make(map[string]digest.BatchEvidence),
		notices: make(map[digest.RecipientKey]storedNotice), versions: make(map[uuid.UUID]int),
		resolving: make(map[digest.RecipientKey]bool), lostReply: make(map[digest.RecipientKey]bool),
	}
}

func (s *memoryBatchStore) Load(ctx context.Context, date string) (digest.BatchEvidence, error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	if err := ctx.Err(); err != nil {
		return digest.BatchEvidence{}, err
	}
	batch := s.batches[date]
	if batch.Counts != nil {
		counts := *batch.Counts
		batch.Counts = &counts
	}
	if batch.Directory != nil {
		directory := *batch.Directory
		directory.Recipients = slices.Clone(directory.Recipients)
		batch.Directory = &directory
	}
	return batch, nil
}

func (s *memoryBatchStore) FreezeCounts(run digest.Run, counts entity.CountsSnapshot) error {
	s.mu.Lock()
	defer s.mu.Unlock()
	if err := run.Admit(); err != nil {
		return err
	}
	date := run.Window().Date
	batch := s.batches[date]
	if batch.Counts != nil {
		if *batch.Counts != counts {
			return domain.ErrConflict
		}
		return nil
	}
	batch.Counts = &counts
	s.batches[date] = batch
	return nil
}

func (s *memoryBatchStore) FreezeDirectory(run digest.Run, countID uuid.UUID, snapshot digest.DirectorySnapshot) error {
	s.mu.Lock()
	defer s.mu.Unlock()
	if err := run.Admit(); err != nil {
		return err
	}
	date := run.Window().Date
	batch := s.batches[date]
	if batch.Counts == nil || batch.Counts.ID != countID || (batch.Counts.Problems == 0 && batch.Counts.Quizzes == 0) {
		return domain.ErrConflict
	}
	if prior := batch.Directory; prior != nil {
		if prior.SnapshotID != snapshot.SnapshotID || prior.RequestID != snapshot.RequestID ||
			!prior.DueAt.Equal(snapshot.DueAt) || !prior.ExpiresAt.Equal(snapshot.ExpiresAt) ||
			!slices.Equal(prior.Recipients, snapshot.Recipients) {
			return domain.ErrConflict
		}
		return nil
	}
	snapshot.Recipients = slices.Clone(snapshot.Recipients)
	batch.Directory = &snapshot
	s.batches[date] = batch
	return nil
}

func (s *memoryBatchStore) ResolveRecipient(ctx context.Context, key digest.RecipientKey) (digest.RecipientCommit, error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	if err := ctx.Err(); err != nil {
		return digest.RecipientCommit{}, err
	}
	if s.resolving[key] {
		return digest.RecipientCommit{}, digest.ErrCommitUnresolved
	}
	return s.notices[key].commit, nil
}

func (s *memoryBatchStore) CommitRecipient(run digest.Run, effect entity.Effect) (digest.RecipientCommit, error) {
	key := digest.RecipientKey{Date: run.Window().Date, RecipientID: effect.RecipientID}
	if s.beforeCommit != nil {
		if err := s.beforeCommit(run, key); err != nil {
			return digest.RecipientCommit{}, err
		}
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	if err := run.Admit(); err != nil {
		return digest.RecipientCommit{}, err
	}
	now := s.clock.Now()
	batch := s.batches[key.Date]
	if batch.Directory == nil || !slices.Contains(batch.Directory.Recipients, effect.RecipientID) ||
		!now.Before(batch.Directory.ExpiresAt) || !now.Before(batch.Counts.ExpiresAt) {
		return digest.RecipientCommit{}, domain.ErrConflict
	}
	s.attempted = append(s.attempted, effect)
	if s.resolving[key] {
		return digest.RecipientCommit{}, digest.ErrCommitUnresolved
	}
	if prior, exists := s.notices[key]; exists {
		if prior.effect != effect {
			return digest.RecipientCommit{}, domain.ErrConflict
		}
		return prior.commit, nil
	}
	commits, losesReply := s.lostReply[key]
	if losesReply {
		delete(s.lostReply, key)
		s.resolving[key] = true
	}
	if !losesReply || commits {
		commit := digest.RecipientCommit{TargetID: effect.TargetID, CommittedAt: now}
		s.notices[key] = storedNotice{effect: effect, commit: commit}
		s.versions[key.RecipientID]++
		if !losesReply {
			return commit, nil
		}
	}
	return digest.RecipientCommit{}, digest.ErrCommitUnresolved
}
