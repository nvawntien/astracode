// Package directory contains Auth-owned, UUID-only moderator snapshot values.
package directory

import (
	"errors"
	"time"

	"github.com/google/uuid"
)

var (
	ErrInvalid     = errors.New("invalid directory request")
	ErrBinding     = errors.New("directory snapshot unavailable or binding differs")
	ErrCapacity    = errors.New("directory capacity exhausted")
	ErrUnavailable = errors.New("directory unavailable")
)

const MaxRecipients = 10000

type Request struct {
	RequestID  string
	DueAt      time.Time
	SnapshotID *string
	PageToken  string
	PageSize   uint32
}

type Binding struct {
	Caller    string
	RequestID uuid.UUID
	DueAt     time.Time
	PageSize  int
}

type Snapshot struct {
	ID                    uuid.UUID
	Binding               Binding
	ObservedAt, ExpiresAt time.Time
	Members               []uuid.UUID
}

type Page struct {
	SnapshotID            uuid.UUID
	ObservedAt, ExpiresAt time.Time
	UserIDs               []string
	NextPageToken         string
}
