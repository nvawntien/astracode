# A/B/C contributor onboarding

Read [shared REST authority/revision policy](../contracts/notification/contract-management.md), [program/F-READY](program.md), [ledger](ledger.json), [shared Actor policy](authorization.md),
[supported design](design.md), [persistence/ports](persistence.md), [contracts](../contracts/notification/README.md)
and canonical Notification/Realtime plus Accepted ADR-0005/0007/0009/0011/0014. The permanent index resolves the sole Integration-owned REST draft and eventual canonical publication; Foundation archive does not remove it.
No named assignment is made here. No implementation or resource use is authorized by this guide alone.

## Select a real Foundation baseline

F-READY is currently **unpublished**. The central owner must complete Foundation, normal lifecycle and the
publication checklist. The reviewed proposal head is not a substitute. The verified `ready_commit` is an ancestor implementation checkpoint. Member branches MUST start from a
verified develop commit containing its committed publication record, not from that earlier checkpoint itself.
The helper also verifies the selected base's actual hosted technical checks through read-only GitHub access; it
does not demand a self-referential CI receipt inside that base. Ordinary unit/contract validation stays offline.
This future command refuses null/unpublished/mismatched receipts or incomplete base CI:

```sh
# Future onboarding, run from the repository only after your own assignment/Apply authorization.
set -eu
git fetch origin
TASK_NOTIFICATION_BRANCH_BASE=$(python3 scripts/notification/member-baseline.py --ref origin/develop)
# The helper requires a committed publication record, ready_commit ancestry, lifecycle receipts and pinned contracts.
# Inspect git worktree list / branch list; stop if your destination/branch already exists.
git worktree add -b feature/add-notification-inbox ../astracode-notification-inbox "$TASK_NOTIFICATION_BRANCH_BASE"
```

For B/C substitute exactly the child/branch/worktree names below. Do not reuse another member's worktree.
The branch base contains the implementation/archive ancestors AND publication record. Record both that base
SHA and the ledger ready_commit, your accountable owner role and pinned contract manifest in your own child
proposal-binding commit; never guess a self-referential publication SHA. Open your own
draft PR targeting develop and obtain your child's formal Gate 1 approval before Apply. This is not approval
to edit the program ledger or another child. If your proposal is archived/missing, ask the program owner for
the approved lifecycle/branch checkpoint; do not recreate it ad hoc.

## A — Inbox / UI

- Child `add-notification-inbox`; branch `feature/add-notification-inbox`; leaf IDs A01–A06, parent cards T04/T11.
- Own inbox use cases, `inbound/http/handler/inbox`, `postgres/inbox*.go`/`recipient_state*.go`, new
  `website/src/features/notifications` inbox/UI files, notification page and own tests.
- Do not edit shared Actor/ports/migration, generated code, Header/AppShell/AuthProvider, router or gateway.
  Session scope is injected through the existing AuthProvider boundary and shared policy contract.
- Start: `make test-notification-unit SLICE=inbox` from F-READY must compile/run its contract probes. After
  implementation, run targeted inbox handler/use-case/repository tests and website typecheck/Vitest.
- Verify coherent list items/page/total/unread_count/version; first read_at with current retry version/count;
  insert/read races; no staff ownership override; lower-version/previous-session responses discarded.
- Owning DB: only after a resource window, `NOTIFICATION_FIXTURE_ALLOW=1 NOTIFICATION_RESOURCE_AUTH_REF=approved-window-reference make test-notification-db SLICE=inbox`.
  Foundation's actual harness/marker/cleanup instructions govern, never a production DSN. Controlled integration
  with realtime/detail adapters follows central wiring; lack of Problem details yields a safe unavailable view.

## B — Moderation / Digest

- Child `add-moderation-notifications`; branch `feature/add-moderation-notifications`; B01–B07, T05/T06.
- Own moderation/digest use cases, feature Kafka adapter, moderation/digest repositories and reviewed
  background count/directory adapters. Shared offset frontier, native DTOs and migrations are Foundation-owned.
- Start: `make test-notification-unit SLICE=moderation`; implement accepted-event moderation mapping and atomic
  effects first. No Problem/Contest server is needed for those tests. Kafka source/topic/key/schema remain M1-06.
- B04 alone waits for ADR-0015 and Auth/Problem native approval before generating/implementing those wire
  adapters. Do not invent a directory protocol, copy a public lookup or treat a partial directory as complete.
  Deterministic internal ports/doubles support scheduler logic meanwhile; no digest activation is implied.
- Verify advisory-lock lifetime/loss, nonzero/zero/unavailable counts, frozen snapshots, complete pages, daily
  uniqueness, Pending+claimed-undecided definition, [09:00,09:15) cutoff and authoritative commit recovery.
- Owning DB: approved `NOTIFICATION_FIXTURE_ALLOW=1 NOTIFICATION_RESOURCE_AUTH_REF=approved-window-reference make test-notification-db SLICE=moderation`; source server/
  private security tests remain separate activation evidence. No free-text moderation detail in this service.

## C — Realtime

- Child `add-notification-realtime`; branch `feature/add-notification-realtime`; C01–C06, T07.
- Own ticket/stream use cases, realtime HTTP handlers, revision adapter and bounded stream fanout tests.
  Do not change Submission SSE, shared Actor/session authority, gateway routes, website shell or signing policy.
- Start: `make test-notification-unit SLICE=realtime`; it compiles shared ticket/snapshot/session probes with no
  external servers. Verify inherited session_iat/session_exp, role transitions/cutoff, wrong purpose/owner,
  unavailable revocation, expired output after pause and identical snapshot visibility/count semantics.
- Owning DB: approved `NOTIFICATION_FIXTURE_ALLOW=1 NOTIFICATION_RESOURCE_AUTH_REF=approved-window-reference make test-notification-db SLICE=realtime`. Separate authorized
  two-replica fixtures measure reconnect/current-state repair, coalescing, p95 visibility and cleanup. These do
  not enable managed replicas or supersede ADR-0007's deployment restriction.

## Commands, PR evidence and escalation

The `make test-notification-*` commands now exist in the Foundation implementation candidate. Their execution
does not publish F-READY: genuine review, lifecycle and publication receipts remain required. Ordinary member unit work needs Go1.25.8, repository
Node22 frontend tools where applicable and the reviewed testkit, not Azure, full Compose or real remote servers.
CI must already register Notification before any member starts; do not wait until final integration.

Run targeted tests plus `GOTOOLCHAIN=go1.25.8 make test-quick` and full `make test` for your reviewed checkpoint,
strict child/all OpenSpec, frozen generation/contract checks and whitespace. Heavy SQL/Kafka/MailHog/replica
tests require explicit coordinated resource authorization, source/limits/markers and proven cleanup.

PR evidence: own child/leaf IDs, exact F-READY SHA/manifest, scenario/test names, command/results/skips, allowed
file diff, concurrency/privacy negatives, external pending gates and feature-disabled state. One child owner
updates tasks/progress; central owner alone handles shared wiring/migration/codegen and program receipts.
Gate 2/merge does not waive staging/archive/activation. No task is complete merely because a double passed.

Contract gap: attach the smallest failing case and compatibility impact, contact the central/Foundation owner
and relevant service owner, stop only the affected adapter and continue unrelated authorized tests. Do not
modify accepted events/ADRs, invent fields, self-approve a gate or patch another member's files.
