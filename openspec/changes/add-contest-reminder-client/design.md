## Context

Implement the reminder vertical slice against the reviewed Foundation and permanent contracts.

Reviewed packet edc70e5 is the historical program proposal; this child is now concrete and exclusively owns NC-08. Read the permanent [supported architecture](../../../docs/architecture/notification/design.md), [shared actor policy](../../../docs/architecture/notification/authorization.md), [persistence/native contracts](../../../docs/architecture/notification/persistence.md) and [program ledger](../../../docs/architecture/notification/program.md).

## Goals / Non-Goals

Accountable role: Central authorization owner. Prerequisites: foundation. One owner updates this child tasks/progress; shared hotspots require Foundation/central coordination. No named members, new event schemas, owner database access, Contest server, deployment or email activation.

## Decisions

**E01 — Freeze and generate reviewed Contest native response/state contract first.** Own `proto/contest/v1/reminder_authorization.proto; generated client; shared approved DTO mapping`. Acceptance: M2-01/Notification native review; Authorize/Resolve/report all complete binding/decision/grant/outcome recovery, no first generation deferred to integration.

**E02 — Implement same-attempt authorize/resolve/report recovery.** Own `outbound/contest; usecase/reminder`. Acceptance: All accepted R01 cases; seal-vs-authorize, no replacement under uncertainty, immutable grant and independent outcome revisions; conflicting replies fail closed.

**E03 — Implement logical aliases and independent channel coordinator.** Own `inbound/kafka/reminder*.go; postgres/reminder*.go`. Acceptance: Normal/catch-up same tuple; per-channel uniqueness; contiguous shared partition frontier and replay effects; no Contest server.

**E04 — Implement local in-app transaction recovery/deadline barrier.** Own `reminder in-app adapter; shared transaction port`. Acceptance: Strict commit cutoff, rollback/fenced-primary proof vs RECOVERING; no SMTP indeterminate state for local effect; gate execution if bound unproven.

**E05 — Verify typed outcomes and durable native recovery.** Own `own reminder/client/SQL tests`. Acceptance: R01/R02 matrix plus lost report/Resolve-stored-outcome, full-binding mismatch, out-of-order revision/conflicting evidence; real remote serialization not claimed.

**E06 — Publish client-ready and M2-01 joint acceptance handoff.** Own `own docs/progress/PR`. Acceptance: Mock client conformance enables M2-01 server development; real schedule/grant/deadline/security proof and activation remain joint owner gates.

No duplicate authorization or offset implementation; reuse Foundation ports/policy/frontier. Approved native generation happens in Foundation tooling or the first affected child adapter task after exact owner review, never first at final integration. Unapproved wire adapters stay blocked, deterministic ports/doubles enable unaffected work.

## Risks / Trade-offs

Remote/security approval and resource windows may delay affected adapters/activation. Do not invent wire fields, interpret skipped tests as evidence or claim live server readiness from doubles. Scope is 5–15 session tasks and one owner; split again before Apply if its actual work exceeds the workflow size.

## Migration Plan

Future only: additive owning Goose versions centrally allocated, flags off and no runtime DDL. Reuse the merged Foundation harness and contract manifest; do not renumber its initial migration or edit another slice files.

## Lifecycle and gates

Own independent Gate 1 before Apply, independent cross-tool/human Gate 2 and exact-head checks before merge to develop. Merge alone is not completion. Normal approved staging validation, explicit official archive authorization and postmerge CI remain required; managed activation has separate owner gates. GOV-01 explicitly approves M1-10 joint staged-evidence/dependency timing; it waives no staging, review, CI, external evidence, archive or activation requirement. See [per-child lifecycle](../../../docs/architecture/notification/program.md#lifecycle-and-governance). No merge/staging/archive is authorized in this checkpoint.


## Notification-owned client sequence and protocol obligations

This remains Propose only: E01–E06 need this child's Gate1/Apply and Foundation lifecycle prerequisite.
Contract/client-first sequencing permits reviewed client conformance before a running Contest server; it
neither approves the native candidate nor establishes remote authorization, scheduling or managed readiness.
M2-01 owns every Contest server/transaction/scheduler; no server functionality is implemented by this child.

| Task / prerequisite | Existing interface and durable boundary | Required acceptance cases |
|---|---|---|
| E01 / own Gate1 and Foundation | Freeze candidate ReminderAuthorizationService with Contest/Notification/Platform review, then pinned generation; map existing ReminderAuthority Authorize/Resolve/RecordOutcome DTOs | Exact binding/decision/grant/outcome/channel/revision/timestamp validation and sanitized failure semantics; no unapproved clients |
| E02 / E01 | Persist one attempt binding before authorize; recover the same attempt on uncertain RPC result; seal only through authoritative no-grant proof | Lost grant response, immutable grant recovery, deferred no-grant reevaluation, definitive denial, unresolved predecessor, authorize-versus-seal, lost outcome report and Resolve recovery |
| E03 / E02 | Reuse EffectUnitOfWork, logical reminder aliases, per-channel uniqueness and contiguous generation-fenced partition frontier | Duplicate fact, different event IDs for one reminder, old revision, normal/catch-up aliases, expired event, independent channel failure and out-of-order replay |
| E04 / E02–E03 | Implement InAppExecutor.CommitAuthorized and DeadlineBarrier with durable uniqueness and primary recovery; never borrow SMTP uncertainty for a recoverable local effect | Exclusive deadline, known rollback, uncertain COMMIT/RECOVERING and fenced primary recovery; strict commit bound remains gated until actual proof |
| E05 / E01–E04 | Typed state/outcome tests plus actual owning SQL and later joint remote tests | Full binding/fence mismatch, decision versus outcome revision, conflicting response, channel/outcome mismatch, delayed/stale worker and report idempotency |
| E06 / E05 | Publish client-ready exact source/doubles and separate M2-01 joint acceptance checklist | A mock-ready client can enable server development, while real serialization/deadline/security/physical fencing and activation remain pending |

For every response, compare the complete contest/revision/recipient/reminder/kind/delivery/attempt/channel/
worker-fence/predecessor binding; never use event arrival, UUID ordering or occurrence time as authority.
Unknown, incomplete or contradictory evidence fails closed and retains unresolved work. Decision revision
and outcome revision are separate. Existing immutable grant and outcome evidence survive lost responses;
idempotent reporting must not replace or silently discard conflicting durable facts.

Use the Accepted ADR0014 baseline: at most30s grant lifetime,2s per RPC within a5s operation budget and
at most3 calls, shortened by remaining absolute deadlines. No retry extends permission. Before start,
require current ownership and a bound attempt/grant; no attempt or retry starts at/after applicable contest
start/not-after. Authorization linearizes in Contest, physical SMTP does not share that SQL atomicity.
An already valid old-revision grant can finish only in its approved window, as accepted by the Orchestrator.
Rescheduling cannot issue a new old-revision grant. Normal/catch-up remain existing logical aliases, not a
new enum or event. The relaxed daily-digest cutoff policy does not apply to this child or ADR0014.

The existing candidate native contract remains unapproved until the actual Contest/Notification/security
owners freeze its exact hash. Its three RPCs already include Resolve and durable outcome recovery; do not
invent a replacement service, direct Contest SQL or eventual-cache authorization. Native syntax is not owner
approval. No requirement for a fully running Contest service precedes client contract/double preparation.

### Verification boundaries

Proposal: strict OpenSpec, current permanent contracts/lifecycle, candidate descriptor syntax, accepted
ADR/event/schema invariants and scope checks. After authorized Apply: deterministic unit/recovery matrix,
Go1.25.8 race/vet and repository quick/full; then actual committed SQL/clock/fence tests registered under the
existing supervisor with separate resource authority. Finally joint Contest server serialization/security
and channel-specific real recovery. Unit fixtures never establish physical commit-before-deadline proof.
Workers stay off when any applicable bound cannot be established. No resource or remote execution now.
