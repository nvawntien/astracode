package digest

import (
	"context"
	"errors"
	"time"

	"github.com/google/uuid"

	"go-judge-system/services/notification/internal/application/port/outbound"
	"go-judge-system/services/notification/internal/domain"
	"go-judge-system/services/notification/internal/domain/entity"
)

var (
	ErrCommitUnresolved = errors.New("digest recipient commit unresolved")
	ErrLateCommit       = errors.New("digest recipient committed at or after cutoff")
)

// BatchEvidence contains the immutable source evidence for one local date.
// A frozen zero count closes the batch. A nonnil directory is a complete population.
type BatchEvidence struct {
	Counts    *entity.CountsSnapshot
	Directory *DirectorySnapshot
}

type DirectorySnapshot struct {
	SnapshotID, RequestID uuid.UUID
	DueAt, ExpiresAt      time.Time
	Recipients            []uuid.UUID
}

type RecipientKey struct {
	Date        string
	RecipientID uuid.UUID
}

type RecipientCommit struct {
	TargetID    uuid.UUID
	CommittedAt time.Time
}

// BatchStore is the digest use case's own persistence boundary. Freeze methods
// accept identical evidence on replay and reject changes. Write methods must
// validate the run and its cutoff in storage as well as the in-process guard.
type BatchStore interface {
	Load(context.Context, string) (BatchEvidence, error)
	FreezeCounts(Run, entity.CountsSnapshot) error
	FreezeDirectory(Run, uuid.UUID, DirectorySnapshot) error
	// ResolveRecipient verifies existing commit evidence on the primary. An empty
	// result with nil error proves no commit and no earlier attempt can still commit.
	// Return ErrCommitUnresolved while the earlier outcome might change.
	ResolveRecipient(context.Context, RecipientKey) (RecipientCommit, error)
	// CommitRecipient atomically commits the daily recipient, inbox item, and
	// version increment once, or returns the existing commit. It must preserve
	// uncertain outcomes for ResolveRecipient and check frozen evidence expiry.
	CommitRecipient(Run, entity.Effect) (RecipientCommit, error)
}

type Fanout struct {
	scheduler *Scheduler
	counts    outbound.ReviewCountsReader
	directory outbound.DigestRecipientDirectory
	store     BatchStore
}

func NewFanout(scheduler *Scheduler, counts outbound.ReviewCountsReader, directory outbound.DigestRecipientDirectory, store BatchStore) *Fanout {
	return &Fanout{scheduler: scheduler, counts: counts, directory: directory, store: store}
}

func (f *Fanout) RunDue(ctx context.Context) (bool, error) {
	return f.scheduler.RunDue(ctx, f.run)
}

// Recover verifies a known recipient's commit even after cutoff. It does not
// start a run, obtain fresh source evidence, or submit a recipient effect.
func (f *Fanout) Recover(ctx context.Context, key RecipientKey) (RecipientCommit, error) {
	date, err := time.ParseInLocation(time.DateOnly, key.Date, f.scheduler.location)
	if err != nil || key.RecipientID == uuid.Nil {
		return RecipientCommit{}, domain.ErrConflict
	}
	return f.resolve(ctx, f.scheduler.windowFor(date), key)
}

func (f *Fanout) run(run Run) error {
	window := run.Window()
	if err := run.Admit(); err != nil {
		return err
	}
	batch, err := f.store.Load(run.Context(), window.Date)
	if err != nil {
		return err
	}
	if batch.Counts == nil && batch.Directory != nil {
		return domain.ErrConflict
	}
	counts, err := f.prepareCounts(run, batch.Counts)
	if err != nil {
		return err
	}
	if counts.Problems == 0 && counts.Quizzes == 0 {
		if batch.Directory != nil {
			return domain.ErrConflict
		}
		return nil
	}
	directory, err := f.prepareDirectory(run, counts, batch.Directory)
	if err != nil {
		return err
	}
	for _, recipient := range directory.Recipients {
		if err := f.applyRecipient(run, counts, directory, recipient); err != nil {
			return err
		}
	}
	return nil
}

func (f *Fanout) applyRecipient(run Run, counts entity.CountsSnapshot, directory DirectorySnapshot, recipient uuid.UUID) error {
	window := run.Window()
	if err := run.Admit(); err != nil {
		return err
	}
	key := RecipientKey{Date: window.Date, RecipientID: recipient}
	prior, err := f.resolve(run.Context(), window, key)
	if err != nil || prior.TargetID != uuid.Nil {
		return err
	}
	if err := run.Admit(); err != nil {
		return err
	}
	now := run.clock.Now()
	if !now.Before(counts.ExpiresAt) || !now.Before(directory.ExpiresAt) {
		return domain.ErrUnavailable
	}
	target := recipientTarget(key)
	commit, err := f.store.CommitRecipient(run, entity.Effect{
		RecipientID: recipient,
		TargetID:    target,
		Channel:     string(entity.InApp),
		Kind:        entity.ModeratorDigest,
		Reference:   entity.Reference{BatchDate: window.Date, ProblemCount: counts.Problems, QuizCount: counts.Quizzes},
		LogicalKey:  "digest:" + target.String(),
	})
	if err != nil {
		return err
	}
	if commit == (RecipientCommit{}) {
		return ErrCommitUnresolved
	}
	return validateCommit(window, key, commit)
}

func (f *Fanout) resolve(ctx context.Context, window Window, key RecipientKey) (RecipientCommit, error) {
	commit, err := f.store.ResolveRecipient(ctx, key)
	if err != nil {
		return RecipientCommit{}, err
	}
	if commit == (RecipientCommit{}) {
		return commit, nil
	}
	return commit, validateCommit(window, key, commit)
}

func validateCommit(window Window, key RecipientKey, commit RecipientCommit) error {
	if commit.TargetID != recipientTarget(key) || commit.CommittedAt.Before(window.DueAt) {
		return domain.ErrConflict
	}
	if !commit.CommittedAt.Before(window.CutoffAt) {
		return ErrLateCommit
	}
	return nil
}

func recipientTarget(key RecipientKey) uuid.UUID {
	return dailyID(key.Date, "recipient/"+key.RecipientID.String())
}

func dailyID(date, purpose string) uuid.UUID {
	return uuid.NewSHA1(uuid.NameSpaceOID, []byte(digestKind+"/"+date+"/"+purpose))
}
