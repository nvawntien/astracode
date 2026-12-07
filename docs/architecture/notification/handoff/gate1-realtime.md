# Gate 1 review packet — Realtime

**Status: prepared for independent review; NOT approved; no child Apply receipt exists.**
Child: `add-notification-realtime`. Accountable owner: **Member 1**. Contributors: Member 1, all C01–C06.
Implementation source baseline: **ba3a36e152b8cfcfe0026142f94ea280f544c0fb**;
implementation ancestor: b058120a8845833122b91b5f9778e4873cd7ba8a. Do not treat PR95 Foundation Gate1 as this review.

## Review identity and one-time decision requested

The concrete child proposal-only binding head and its draft develop-targeting PR are **not yet created** by the
assigned owner. Reviewer must record those actual values before approval; no placeholder is an approval.
This packet is complete review material, not a fabricated exact-head review. Tonight's handoff checkpoint
(the exact commit posted on PR95) supplies immutable supplemental scope/assignment; the child owner imports
only their planning/binding material onto ba3a36e and records that source. The Gate1 review compares that
proposal-only delta against ba3a36e and discloses inherited unmerged Foundation in the develop diff. Obtain
explicit reviewer/Orchestrator acceptance of this DEV-READY-scoped comparison; never silently call the full
PR diff proposal-only or approve inherited runtime work as this child.

Request one independent Gate1 approval for all assigned task designs and one explicit **bounded Apply**:
C01–C03 local implementation and deterministic tests; C04 fixture construction/deterministic reconnect cases only. No live replicas/performance run or gateway activation.
Other tasks remain assigned, not automatically approved for early execution. Any requested conditional later
Apply must state its exact Foundation/owner/resource prerequisites and be explicitly granted; otherwise obtain
that affected scope authorization when available. No approval request is required after each successful
already-permitted task. No resource, feature merge, staging/archive or activation permission is requested here.

Before starting feature code, central ledger owner records real gate1/apply evidence/history and child reviewed
contract refs; child owner records implementation_base. Supply a documentation-only binding commit to the
child, not a whole new R10 runtime/ledger snapshot. See [start procedure](README.md#one-time-child-start-then-unattended-progress).
Do not amend the central ledger as the feature owner or infer receipts from this packet's existence.

## Exact reviewed sources and requirement ownership

- [Proposal](../../../../openspec/changes/add-notification-realtime/proposal.md),
  [design](../../../../openspec/changes/add-notification-realtime/design.md),
  [tasks](../../../../openspec/changes/add-notification-realtime/tasks.md),
  [exclusive delta](../../../../openspec/changes/add-notification-realtime/specs/realtime-updates/spec.md).
- Exclusive behavioral ownership: **NTF-RT01, NTF-RT02 and NTF-RT03 only (eleven scenarios)**. No duplicate requirement, new feature, accepted ADR rewrite,
  event/schema change or canonical spec edit. Existing proposal header identifies F-21/NFRs/ADRs.
- Detailed assigned sequence, I/O/errors, files and acceptance: [Member 1 prompt](member-1-realtime.md).
- [Persistence/native ports](../persistence.md), [shared authorization](../authorization.md),
  [program/lifecycle](../program.md), [DEV-READY hashes/evidence](../dev-ready.json).
- Sole REST draft: [notification.openapi.yaml](../../../../openspec/changes/integrate-notifications-core/contracts/notification.openapi.yaml),
  revision notification-rest-r1, SHA256 `84ee04e2ae59453a812d07790d13dc55fb8aa18552fc03c37c6899c5cc1f8340`.
  [Cases](../../contracts/notification/api-cases.json) and [contract change policy](../../contracts/notification/contract-management.md).
  All additions NON-BREAKING; operation contracts are not silently changed or republished.

## Complete task coverage and dependency review

| Task | Assignee | Objective | Prerequisites / gate | Required acceptance focus |
|---|---|---|---|---|
| C01 | Member 1 | Wrap shared session-bound tickets | Frozen Tickets/Actor/Revocations; no new crypto | Wrong purpose/key/owner/expiry/cutoff/outage; original session bounds |
| C02 | Member 1 | Coherent snapshots/bounded polling | Frozen RevisionReader/schema2; own read adapter | Commit/rollback, role-scope isolation, bounded multi-tab polling |
| C03 | Member 1 | Bounded SSE/output authorization | C01+C02, isolated HTTP router | Origin/slots, pause/expiry/revocation, flush/cancel/slow/write cleanup |
| C04 | Member 1 | Reconnect/two-replica fixture source | C02+C03; deterministic local reader now, real resource later | Current repair, Last-Event-ID not replay, missed wakeup/other replica |
| C05 | Member 1 | Actual auth/concurrency acceptance | F-READY and registered owning SQL/resource window | Role/session/cutoff transitions, real snapshot/isolation/coalescing races |
| C06 | Member 1 | Visibility/resources/Gate2 packet | C01–C05 + authorized measurement + exact-head CI | Actual two-replica p95<=10s and cleanup; independent review |

All boxes remain unchecked. Source code and acceptance can be partial, but task completion requires the
whole recorded criterion; synthetic fixtures/assignment/CI compilation cannot stand in for real SQL or remote
proof. Full prompt defines per-task Definition of Done and required positive/negative/concurrency cases.

## API, session and database contracts

Own issueMyNotificationStreamTicket and streamMyNotificationChanges under the sole reviewed REST r1.
Snapshot={version,unread_count}; changed={version}; no content/replay. Native RevisionReader and shared
Actor/Tickets already exist; use them rather than copying Submission SSE or adding a new policy/signing stack.
Original sessioniat/sessionexp remain authoritative,60s ticket admission,5min connection cap,15s heartbeat,
revocation/expiry before private output, owner-only/digest-role predicate identical to REST. Different role
connections for one user may share durable version polling but must never share an unauthorized cached count.

Own realtime usecase/handlers, outbound/stream and postgres/revision*.go; no UI, mutation, migration, gateway,
public route, provider/shell or Submission edit. Do not depend on Member 2's unmerged code; implement the frozen
read port independently. No Kafka consumer or private native service is introduced. Local configured caps and
two-replica fixtures are not managed sizing/replica/deployment authority. Platform ingress/identity and shared
configuration remain centrally gated.

## Resource and test evidence boundaries

Current M0-14 exclusive window blocks new local tests/builds/fixtures until explicit release. No local
verification is claimed for this handoff. Baseline actual Foundation probes/SQL/CI remain historical immutable
evidence. After hold release, ordinary slice unit/feature tests require the child Apply approval but no cloud.
Any SQL/Kafka/two-replica/measurement run needs separate resource authority, exact committed source, caps and
cleanup. Baseline fixture slice commands do not automatically select newly written feature SQL tests: central
harness registration and non-skipped selected case evidence are required.

Run own slice probe and new feature tests, contract/lifecycle validators (never proposal snapshot guard),
quick/full, strict child/all OpenSpec, UI checks where owned, whitespace and exact-head hosted CI under the
appropriate gates. Required commands are in the member prompt. Existing206 event tests and accepted boundaries
remain unchanged. No test or protection may be weakened to pass. External readiness is not inferred from doubles.

## Reviewer checklist — complete once, not task-by-task

- [ ] Actual child draft PR/head and immutable handoff reference recorded; independent reviewer differs from author.
- [ ] Reviewer/Orchestrator explicitly accepts the scoped DEV-READY comparison and exact bounded Apply request.
- [ ] F-21/NFR/ADR scope and behavioral-only exclusive delta agree; all scenarios testable and no new business policy.
- [ ] All assigned tasks/file ownership/dependencies/DoD in the linked prompt are accepted; one owner,5–15 tasks.
- [ ] Frozen REST/native/event/schema/Actor boundaries respected; pending owner contracts remain ungenerated.
- [ ] Resource hold/windows, actual SQL/remote gates and no activation/public integration are explicit.
- [ ] Proposed tests map to scenarios; Foundation probe success does not claim these future tests passed.
- [ ] Central documentation-only ledger binding, child accounting and source/evidence ancestor procedure reviewed.
- [ ] No merge/staging/archive/deployment/activation/bypass authority is implied; F-READY still unpublished.

Remaining selective gates: C04 real two-replica acceptance, C05/C06 full execution/completion require F-READY and separate SQL/replica/measurement resource authorization, actual evidence and platform integration gates.

## Receipt fields and final lifecycle

Approval must identify exact reviewed40-character child head, child ID, author, actual independent reviewer,
actual review reference, UTC time, result and precise scope; explicit Apply is a separate record. The central
owner records these using the existing evidence schema, not an invented GitHub identity. A subsequent metadata
commit may cite the reviewed ancestor; it is not automatically covered if runtime/contracts change.

Child progresses without repeated approval only inside that approved scope. On blocker, write own progress,
leave task unchecked and take another allowed task. Completion later requires all task evidence and independent
cross-tool/human Gate2, normal protected checks and separately authorized lifecycle. DEV-READY permits no
feature merge/staging/archive; GOV-01 waives none of those gates. No action in this packet executes them.
