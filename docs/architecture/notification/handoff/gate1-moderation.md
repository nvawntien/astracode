# Gate 1 review packet — Moderation and Digest

**Status: prepared for independent review; NOT approved; no child Apply receipt exists.**
Child: `add-moderation-notifications`. Accountable owner: **Member 3**. Contributors: Member 3, all B01–B07.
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
B01/B02 accepted-event mapping and local atomic-effect adapter work; B03/B05 logic against frozen internal ports and deterministic doubles only. No digest worker activation.
Other tasks remain assigned, not automatically approved for early execution. Any requested conditional later
Apply must state its exact Foundation/owner/resource prerequisites and be explicitly granted; otherwise obtain
that affected scope authorization when available. No approval request is required after each successful
already-permitted task. No resource, feature merge, staging/archive or activation permission is requested here.

Before starting feature code, central ledger owner records real gate1/apply evidence/history and child reviewed
contract refs; child owner records implementation_base. Supply a documentation-only binding commit to the
child, not a whole new R10 runtime/ledger snapshot. See [start procedure](README.md#one-time-child-start-then-unattended-progress).
Do not amend the central ledger as the feature owner or infer receipts from this packet's existence.

## Exact reviewed sources and requirement ownership

- [Proposal](../../../../openspec/changes/add-moderation-notifications/proposal.md),
  [design](../../../../openspec/changes/add-moderation-notifications/design.md),
  [tasks](../../../../openspec/changes/add-moderation-notifications/tasks.md),
  [exclusive delta](../../../../openspec/changes/add-moderation-notifications/specs/notification/spec.md).
- Exclusive behavioral ownership: **NC-03 and NC-04 only (seven scenarios)**. No duplicate requirement, new feature, accepted ADR rewrite,
  event/schema change or canonical spec edit. Existing proposal header identifies F-21/NFRs/ADRs.
- Detailed assigned sequence, I/O/errors, files and acceptance: [Member 3 prompt](member-3-moderation.md).
- [Persistence/native ports](../persistence.md), [shared authorization](../authorization.md),
  [program/lifecycle](../program.md), [DEV-READY hashes/evidence](../dev-ready.json).
- Sole REST draft: [notification.openapi.yaml](../../../../openspec/changes/integrate-notifications-core/contracts/notification.openapi.yaml),
  revision notification-rest-r1, SHA256 `84ee04e2ae59453a812d07790d13dc55fb8aa18552fc03c37c6899c5cc1f8340`.
  [Cases](../../contracts/notification/api-cases.json) and [contract change policy](../../contracts/notification/contract-management.md).
  All additions NON-BREAKING; operation contracts are not silently changed or republished.

## Complete task coverage and dependency review

| Task | Assignee | Objective | Prerequisites / gate | Required acceptance focus |
|---|---|---|---|---|
| B01 | Member 3 | Safe author outcome plan | Accepted two moderation events; no live server | Problem/quiz,3decisions, failed-only precheck, exact IDs/privacy |
| B02 | Member 3 | Atomic receipts/effects/frontier | B01 + Foundation ports/store/frontier; conflict disposition resolution | Concurrent duplicate, immutable conflict, rollback, unsupported/rebalance/gaps |
| B03 | Member 3 | 09:00 scheduler/lock policy | Clock/lock double now; central persisted fence/cutoff proof later | Local09:00/09:15, lock loss, no backlog, outage vs zero |
| B04 | Member 3 | Reviewed count/directory clients | ADR0015+Auth/Problem exact native/security approval before generation | Snapshot/page binding, lost response, expiry/mTLS/budget/queue conformance |
| B05 | Member 3 | Frozen evidence/unique restartable fanout | B03 logic; B04 for real adapters; central schema/cutoff mapping | Complete vs partial snapshots, daily uniqueness, restart/uncertain commit/cutoff |
| B06 | Member 3 | Privacy/owning SQL acceptance | Implemented cases + F-READY + fresh registered resource window | Real atomicity/locks/uniqueness/rollback; no raw details or PII |
| B07 | Member 3 | Evidence/source-readiness gates | Actual preceding criteria + exact-head CI | NC-03/04 matrix, remote gates honest, independent review |

All boxes remain unchecked. Source code and acceptance can be partial, but task completion requires the
whole recorded criterion; synthetic fixtures/assignment/CI compilation cannot stand in for real SQL or remote
proof. Full prompt defines per-task Definition of Done and required positive/negative/concurrency cases.

## Event, database and owner contracts

Consume only astracode.problem.pre-check-completed.v1 and astracode.problem.moderation-decided.v1 for this child,
source astracode/problem-service, topic astracode.problem.events, exact subject key, content-review cohort.
Use permanent accepted schemas/registry and shared decoder; Notification's Contest consumer belongs elsewhere.
No event/ADR change is proposed. Payload.user_id is recipient. Safe review/decision/reference data only.

Transaction Store/frontier, Actor, shared ports and schema2 are frozen. B owns feature moderation/digest SQL
files; never edits Foundation transaction.go or another service's database. Conflict has no separate transport
category in frozen schema2: hold unresolved record, request reviewed disposition, never mark completed to ack.
Digest run generation/request/expiry persistence needs a reviewed mapping, not invented columns. Shared migration
allocation and strict commit-deadline proof are central; the packet makes these selective acceptance blockers.

ADR0015 is Proposed. Auth directory and Problem count/queue contracts require actual owners. No generation or
wire adapters until approved. Reviewed native counts/directory can be mocked through existing internal ports
for logic; a completed double does not prove eligible recipients, complete remote snapshots or durable cutoff.
Accepted daily09:00/[09:00,09:15), no backlog, zero=no effect, frozen successful snapshots, durable uniqueness
and dedicated advisory lock are unchanged. No Notification-to-Problem moderation-detail RPC.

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

Remaining selective gates: B04 requires F-READY/appropriate scope plus actual ADR0015/Auth/Problem native/security/generation acceptance. Persistent B03/B05 needs reviewed schema/helper mapping. B06/B07 require actual Foundation/resource/source proof.

## Receipt fields and final lifecycle

Approval must identify exact reviewed40-character child head, child ID, author, actual independent reviewer,
actual review reference, UTC time, result and precise scope; explicit Apply is a separate record. The central
owner records these using the existing evidence schema, not an invented GitHub identity. A subsequent metadata
commit may cite the reviewed ancestor; it is not automatically covered if runtime/contracts change.

Child progresses without repeated approval only inside that approved scope. On blocker, write own progress,
leave task unchecked and take another allowed task. Completion later requires all task evidence and independent
cross-tool/human Gate2, normal protected checks and separately authorized lifecycle. DEV-READY permits no
feature merge/staging/archive; GOV-01 waives none of those gates. No action in this packet executes them.
