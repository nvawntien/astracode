Implements: F-21 | Addresses: NFR-R04, NFR-S13, NFR-O01 | Follows: ADR-0005, ADR-0007

## Why

Notification producers and consumers need one reviewed event contract before they can integrate moderation
outcomes, failed pre-checks and contest reminders. Defining the shared envelope and first M1/M2 event types now lets the feature changes build
against the same payloads, identity and compatibility rules.

## What Changes

- Add **NON-BREAKING** draft contracts for the new domain events identified in ADR-0007 for M1/M2 producers.
- Define the common envelope, producer topics, aggregate keys, event identity and payload rules for those contracts.
- Provide versioned JSON Schemas, synthetic examples and reproducible contract checks for the core Notification
  integrations.
- Describe consumer requirements for redelivery, version switching, invalid events and additive fields.
- Exclude runtime publishers, consumers, inbox APIs, realtime updates, email delivery, database changes, and
  changes to judge commands, gateway routes or protobuf. Those changes retain their own scope.

## Capabilities

### New Capabilities

- `notification`: Establish the event contract requirements that allow Notification and other consumers to integrate
  with the first M1/M2 domain events. User-facing delivery belongs to M1-10.

### Modified Capabilities

None.

## Impact

- Adds draft files under `docs/architecture/contracts/events/`. M1-06 will index the reviewed files in the
  contracts README; the currently published index is unchanged by the draft.
- Notification, Problem, Contest, Submission, Auth and Learning use the contracts in their respective changes.
  Analytics is an expected downstream consumer. M1-13 owns the relay and its runtime guarantees.
- This Gate 1 draft uses accepted ADR-0005 and accepted ADR-0007 on `develop`. Review the contract choices and
  ownership before finalizing. M1-10 remains responsible for notification delivery.

## Review refinement

Include independent standings finalization and actual Pending-transition facts, judged applicability and track,
reminder logical identity/revision/window, consumer routing and lossless raw-wire validation. The design's
semantic and KPI handoffs record unresolved approvals without expanding runtime scope. Gate 1 remains open.

Round 2 preserves all accepted corrections and refines cohort mapping, optional-field compatibility, exact
numeric identity lexemes, supported two-track classification and conflict fixtures. All 14 types now appear
in the primary design inventory. Runtime work remains with its owning milestones; approval blockers remain.
