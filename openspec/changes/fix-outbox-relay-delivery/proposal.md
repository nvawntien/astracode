Current status: Gate 1 approved; bounded apply authorized for isolated tasks 1.1–1.4 only. The original proposal
below describes full intended delivery; progress.md and review-continuation.md record the bounded implementation
and remaining gates. Product workload PR #91 is a separate unmerged proposal, not an accepted requirement.

Addresses: NFR-R01, NFR-A03, NFR-R02, NFR-R04, NFR-O01, NFR-S13, NFR-D05 | Follows: ADR-0005, ADR-0007, ADR-0011

## Why

Submission commits its durable judge request with the Submission and Attempt, but the relay has no claim or ordering
and permanently skips requests after five failed polls. M1-13 must supply recoverable shared publication before
additional domain-event producers depend on it, preserving the active M0-14 diagnostics work.

## What Changes

- Introduce a shared outbox delivery core and owning-database store with replica-safe claiming, stale-owner fencing,
  durable per-stream ordering, independent publication identities and time-based retry/backoff.
- Migrate Submission with a new Goose SQL version and expected-version update. Preserve accepted requests and the
  create/rejudge transaction; move legacy exhausted work into visible recoverable failure rather than losing it.
- Publish persisted bytes/key unchanged, handle acknowledgement/status-write uncertainty as possible redelivery,
  and provide privacy-safe failure observation, alert rules and scoped operator recovery.
- Provide reusable domain-publication support for accepted ADR-0005 dual-version invariants using synthetic
  contracts only. M1-06 owns real envelope/payload schemas and domain event inventory; no new business producer here.
- Integrate with M0-14 only after its reviewed code merges (or explicit Orchestrator-approved equivalent integration).
  Preserve its correlation implementation, readiness interface, metrics and legacy compatibility fixtures.

**Compatibility:** NON-BREAKING judge wire behavior: no payload, key, topic, business validation or AttemptID fence
change. Internal store/relay interfaces and Submission schema change; coordinated reader cutover is required and
is not a claim of mixed-old/new relay runtime compatibility. Drafts classify these separately.

## Capabilities

### New Capabilities

- `outbox-delivery`: durable publication lifecycle, claims, ordered retry, failure visibility and controlled recovery.

### Modified Capabilities

- `submission`: add durable judge-request recovery and byte/attempt compatibility obligations. Existing atomic
  creation, atomic rejudge and current-attempt result requirements remain unchanged.

## Impact

Implementation targets `pkg/outbox/`, Submission's outbox repository/publisher/relay, wiring, migrations and expected
schema version; telemetry adapters/rules integrate with M0-14. No public HTTP/gRPC/protobuf route or event-schema
change, no Worker refactor, no domain-event producer implementation, no general Kafka DLT replay (M4-05), no Contest
implementation, no entitlement work, no runtime resource changes in this planning session.

Planning is based on `develop` a395294d89933c96354ab38512609b1d08178a39 and M0-14 PR #84 head
491862d485803f103529bf4b34abf0067f9fdbce. See `assessment.md`, `integration.md`, `contracts/relay.md`,
`contracts/observability.md` and `handoffs.md` for exact evidence, overlap, contract boundaries and proposed
Orchestrator-owned delivery-plan corrections. Full integration remains gated; current bounded task evidence is in progress.md. No merge or deployment is authorized.

## Gate 1 review follow-up

M1-13-01: validated versioned lane registry and uniqueness/evolution barriers. M1-13-02: free-slot claims and
supervised bounded SyncProducer helpers, not goroutine cancellation. M1-13-03: durable legacy DML freeze plus
externally verified old-publisher exclusion, bounded resumable migration and forward-only activation. M1-13-04:
reject invalid enqueue, retry repaired dependencies, quarantine irreparable data with separate remediation review.
M1-13-05: distinct send/failure/uncertainty/history counters and explicit legacy metric interpretation.
These are planning amendments only; the original task authorization and member/resource gates remain unchanged.
