package domain

import "time"

type Metadata struct {
	Title     string
	Draft     Schedule
	CreatedAt time.Time
}

type JudgedFact struct {
	Fingerprint string
	ID          string
	Binding     AdmissionBinding
	Submission  StandingSubmission
}

type ResultState struct {
	Revision          int64
	Finalized         bool
	Rows              []Standing
	SnapshotID        string
	SourceSnapshotIDs []string
	RatingInputID     string
	FactID            string
	PublicationID     string
	FinalizedAt       time.Time
}

type ReconciledOperation struct {
	Binding    AdmissionBinding
	Status     string
	Submission *StandingSubmission
	FenceID    string
}

type ReconciliationBatch struct {
	SnapshotID string
	Complete   bool
	Operations []ReconciledOperation
}

type FinalizationPublication struct {
	ContestID string
	State     ResultState
}
