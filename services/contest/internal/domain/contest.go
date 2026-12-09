package domain

import "time"

type Schedule struct {
	Revision   int64
	StartsAt   time.Time
	EndsAt     time.Time
	ProblemIDs []string
}

type Intent struct {
	OperationID string
	Schedule    Schedule
}

type ReservationEvidence struct {
	OperationID         string
	ContestID           string
	Revision            int64
	StartsAt            time.Time
	EndsAt              time.Time
	ConfirmedProblemIDs []string
}

type Contest struct {
	ID                       string
	CurrentRevision          int64
	Pending                  *Intent
	LastConfirmedOperationID string
}

type Registration struct {
	ID     string
	UserID string
}

type Reminder struct {
	ID        string
	FactID    string
	ContestID string
	Revision  int64
	UserID    string
}

type RegistrationPublication struct {
	ContestID    string
	Registration Registration
	OccurredAt   time.Time
}
