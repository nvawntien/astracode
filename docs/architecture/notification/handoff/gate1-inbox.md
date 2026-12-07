# Gate 1 review packet — Inbox and UI

**Status: prepared for independent review; NOT approved; no child Apply receipt exists.**
Child: `add-notification-inbox`. Accountable owner: **Member 2**. Contributors: Member 2 backend (A01–A03/A05–A06); Member 4 UI (A04), accountable to Member 2.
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
A01–A03 local implementation and deterministic tests; A04 isolated UI module/mocks. No public route or shell/provider integration.
Other tasks remain assigned, not automatically approved for early execution. Any requested conditional later
Apply must state its exact Foundation/owner/resource prerequisites and be explicitly granted; otherwise obtain
that affected scope authorization when available. No approval request is required after each successful
already-permitted task. No resource, feature merge, staging/archive or activation permission is requested here.

Before starting feature code, central ledger owner records real gate1/apply evidence/history and child reviewed
contract refs; child owner records implementation_base. Supply a documentation-only binding commit to the
child, not a whole new R10 runtime/ledger snapshot. See [start procedure](README.md#one-time-child-start-then-unattended-progress).
Do not amend the central ledger as the feature owner or infer receipts from this packet's existence.

## Exact reviewed sources and requirement ownership

- [Proposal](../../../../openspec/changes/add-notification-inbox/proposal.md),
  [design](../../../../openspec/changes/add-notification-inbox/design.md),
  [tasks](../../../../openspec/changes/add-notification-inbox/tasks.md),
  [exclusive delta](../../../../openspec/changes/add-notification-inbox/specs/notification/spec.md).
- Exclusive behavioral ownership: **NC-02 only (six scenarios)**. No duplicate requirement, new feature, accepted ADR rewrite,
  event/schema change or canonical spec edit. Existing proposal header identifies F-21/NFRs/ADRs.
- Detailed assigned sequence, I/O/errors, files and acceptance: [backend prompt](member-2-inbox.md) and [UI prompt](member-4-ui.md).
- [Persistence/native ports](../persistence.md), [shared authorization](../authorization.md),
  [program/lifecycle](../program.md), [DEV-READY hashes/evidence](../dev-ready.json).
- Sole REST draft: [notification.openapi.yaml](../../../../openspec/changes/integrate-notifications-core/contracts/notification.openapi.yaml),
  revision notification-rest-r1, SHA256 `84ee04e2ae59453a812d07790d13dc55fb8aa18552fc03c37c6899c5cc1f8340`.
  [Cases](../../contracts/notification/api-cases.json) and [contract change policy](../../contracts/notification/contract-management.md).
  All additions NON-BREAKING; operation contracts are not silently changed or republished.

## Complete task coverage and dependency review

| Task | Assignee | Objective | Prerequisites / gate | Required acceptance focus |
|---|---|---|---|---|
| A01 | Member 2 | Coherent owner-filtered list/count/version | Frozen InboxStore/schema2; SQL proof resource-gated | Snapshot/tie/empty/owner/digest and insert/read races |
| A02 | Member 2 | Three strict owned REST adapters | Frozen Actor and r1; mock InboxStore sufficient for local adapters | API-01..05/10/11/14; malformed/anonymous/spoofed/foreign errors |
| A03 | Member 2 | First-read idempotency/current retry response | A01 snapshot/lock convention; A02 shape; SQL window later | Same timestamp, one bump, concurrent read/insert/retry/rollback |
| A04 | Member 4 | Scope-safe UI and controlled references | Mock r1; Member 2 output shape; central live scope/detail integration gated | Old/lower/equal conflict replies, logout/user/role change, no blind decrement |
| A05 | Member 2 | Actual SQL/HTTP/UI acceptance | A01–A04; F-READY and authorized registered feature fixture | Non-skipped owning races/privacy plus UI/error/example conformance |
| A06 | Member 2 | Evidence/independent Gate2 request | Actual A01–A05 acceptance and exact-head CI | Scenario/source matrix; quick/full; independent review, no lifecycle fiction |

All boxes remain unchecked. Source code and acceptance can be partial, but task completion requires the
whole recorded criterion; synthetic fixtures/assignment/CI compilation cannot stand in for real SQL or remote
proof. Full prompt defines per-task Definition of Done and required positive/negative/concurrency cases.

## Ownership and cross-owner contracts

Member 2 owns only inbox usecases/handlers, postgres/inbox*.go and recipient_state*.go, their tests and child accounting.
Member 4 owns only website/src/features/notifications and website/tests/notifications-*.test.*. UI commits are
reviewed/imported into the one Inbox PR by Member 2; no extra develop-targeting child PR or shared branch writes.
Central owns migrations, shared ports/policy, router/config/gateway, Header/AppShell/AuthProvider and actual
page/shell registration. Both contributors must review an operation change; neither edits the sole REST draft.

Required operations: listMyNotifications; getMyNotificationUnreadCount; markMyNotificationRead. Reviewed r1
path, request/response and error mapping are authoritative. REST subject/version stay exact strings. No private
RPC is added. Problem historical detail is an external candidate, not an implemented/approved endpoint; safe
unavailable UI is permitted. The live credential-generation signal is not exposed by current AuthProvider;
local injected-scope testing is permitted, actual integration needs central review. NC-03 belongs to Moderation,
NTF-RT01–03 to Realtime; the UI consumes those approved interfaces without duplicating their delta ownership.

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

Remaining selective gates: A05/A06 full execution/completion requires Foundation dependency satisfaction and actual feature SQL/integration/check evidence. A04 real Problem detail and frontend credential-generation integration stay selectively gated.

## Receipt fields and final lifecycle

Approval must identify exact reviewed40-character child head, child ID, author, actual independent reviewer,
actual review reference, UTC time, result and precise scope; explicit Apply is a separate record. The central
owner records these using the existing evidence schema, not an invented GitHub identity. A subsequent metadata
commit may cite the reviewed ancestor; it is not automatically covered if runtime/contracts change.

Child progresses without repeated approval only inside that approved scope. On blocker, write own progress,
leave task unchecked and take another allowed task. Completion later requires all task evidence and independent
cross-tool/human Gate2, normal protected checks and separately authorized lifecycle. DEV-READY permits no
feature merge/staging/archive; GOV-01 waives none of those gates. No action in this packet executes them.
