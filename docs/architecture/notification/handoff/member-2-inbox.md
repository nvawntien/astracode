# Member 2 — accountable Inbox backend owner

Paste this whole document as your implementation brief. You own `add-notification-inbox`, tasks **A01–A03,
A05–A06**; you are also accountable for accepting Member 4's **A04** into the same child. You are not expected
to implement Realtime, moderation producers, SMTP, reminders or shared infrastructure.

## Authority, baseline and start

Your assignment is approved; **your child's Gate 1/Apply is not yet approved**. Read the [Inbox Gate 1 packet](gate1-inbox.md)
and [one-time lifecycle setup](README.md#one-time-child-start-then-unattended-progress). After that single bounded
approval, execute A01–A03 without asking permission after each successful task. A05/A06 acceptance waits for
normal prerequisites/resource evidence. Record blockers and continue an independent permitted part.
M0-14's current exclusive host window prohibits all new local builds/tests/fixtures until explicit release.

Use `ba3a36e152b8cfcfe0026142f94ea280f544c0fb`, with implementation_base b058120a8845833122b91b5f9778e4873cd7ba8a.
Actual F-READY is unpublished. REST r1 hash is
`84ee04e2ae59453a812d07790d13dc55fb8aa18552fc03c37c6899c5cc1f8340`; schema2/ports pins are in
[dev-ready.json](../dev-ready.json). Never pull later R10 runtime changes into this baseline.

```sh
# Ordinary Git only during the hold; stop if branch or destination already exists.
git fetch origin
git worktree list
git branch --list feature/add-notification-inbox
git cat-file -e ba3a36e152b8cfcfe0026142f94ea280f544c0fb^{commit}
git worktree add -b feature/add-notification-inbox ../astracode-notification-inbox ba3a36e152b8cfcfe0026142f94ea280f544c0fb
```

Read root AGENTS, your child [proposal](../../../../openspec/changes/add-notification-inbox/proposal.md),
[design](../../../../openspec/changes/add-notification-inbox/design.md), [tasks](../../../../openspec/changes/add-notification-inbox/tasks.md),
[NC-02 delta](../../../../openspec/changes/add-notification-inbox/specs/notification/spec.md),
[Actor policy](../authorization.md), [persistence](../persistence.md),
[REST r1](../../../../openspec/changes/integrate-notifications-core/contracts/notification.openapi.yaml),
[API cases](../../contracts/notification/api-cases.json) and Accepted ADR0005/0007/0011.
Use committed requirements; do not reread product documents during Apply.

## Your exclusive files and collaboration

Create feature files (currently absent) only in:
`services/notification/internal/application/usecase/inbox/`,
`internal/adapter/inbound/http/handler/inbox/`,
`internal/adapter/outbound/persistence/postgres/inbox*.go` and `recipient_state*.go` including owned tests.
Paths after the first are relative to services/notification. Feature-private inbound interfaces may live beside
your use cases; do not modify frozen shared port signatures. Own your child's proposal/design/tasks/progress,
its exclusive task JSON and evidence under `docs/architecture/notification/evidence/add-notification-inbox/`
except the Member4-owned `a04/` subtask evidence/progress subtree.

Member 4 exclusively owns A04 files in `website/src/features/notifications/`,
`website/tests/notifications-*.test.*` and the `a04/` evidence/progress subtree above. Do not edit those without coordination. No Member 4 edits to Go or child
checkbox/ledger files. Member 4 works on `task/add-notification-inbox-a04-ui` from the same baseline and sends
reviewed commit IDs/evidence. You inspect and cherry-pick only those owned UI commits into the Inbox branch;
there is **one** develop-targeting Inbox draft PR, owned by you. This is source integration in an unmerged child,
not permission to merge a GitHub PR. No task-submission approval from the busy Orchestrator is needed.

Do not edit migrations, domain Actor/tickets/entities, outbound/ports.go, postgres/schema.go/transaction.go,
shared testkit, router/container/config, Makefile/CI/harness, pkg/response, API authority, generated proto,
Envoy, AuthProvider/Header/AppShell or Member 1/3 files. Shared needs go to the central owner with a failing case.
No new API page route or public integration is enabled in DEV-READY.

## Existing contracts and separation of responsibilities

Reuse `outbound.InboxStore` exactly:
`ListOwned(ctx, auth.Actor, page, limit) (entity.Snapshot,error)`;
`CountUnread(ctx, auth.Actor) (entity.Snapshot,error)`;
`MarkReadOwned(ctx, auth.Actor, uuid.UUID) (entity.ReadState,error)`.
Existing native values: `entity.Item/Reference/Snapshot/ReadState`; version is int64 internally, decimal string
on the wire. The sole shared policy is `auth.Actor.Check` plus `Actor.Visible`; trusted actor construction is
in `inbound/http/trust`. Never accept a user_id body/query override or build a separate staff bypass.

Repository owns SQL/isolation/locking and row-to-entity mapping. Use case calls the shared Actor check, validates
business arguments and delegates to the port; it does not parse Gin input or assemble SQL. Handler parses the
strict REST shape, obtains already trusted Actor, calls the use case, maps domain errors and projects native
values to the existing response envelope. Do not adapt shared response helpers in a way that discards original
session iat/exp. Existing Problem handlers and `pkg/response/response.go` illustrate thin Gin adapters; copying
legacy role handling or CodeInternalError=50001 would be wrong.

REST operations you own, all NON-BREAKING additions (no registration/activation here):

| Operation | Input | Successful output |
|---|---|---|
| listMyNotifications | GET /api/v1/notifications, page default1, limit default20/max100 | `{status:success,code:20000,msg:"",data:{items,page,limit,total,total_pages,unread_count,version}}` |
| getMyNotificationUnreadCount | GET /api/v1/notifications/unread-count, no body/query | Same envelope, data `{unread_count,version}` |
| markMyNotificationRead | PATCH /api/v1/notifications/{notification_id}/read, only `{is_read:true}` | Same envelope, data `{id,read_at,unread_count,version}` |

No GET/ticket body, unknown/repeated/empty query, extra body keys or trailing JSON values. Canonical UUID path.
Malformed pagination/query=>400/40000; bad read body=>400/40001; UUID=>400/40002. Unauthenticated/expired=>the
reviewed401/40100–40102 mapping; unsupported role=>403/40300; missing/foreign/hidden=>404/40400 even for staff;
revocation/DB temporary failure=>503/50300; unexpected=>500/50000. Never echo SQL/claims. Cache-Control:no-store;
correlation is not identity. Never use successful empty state for service failure. Test exact r1 schemas/examples.

## A01 — coherent page, unread count and version

**Business/requirements:** NC-02 owned safe history, deterministic newest-first ordering and one visibility
predicate for rows/totals/count. API-01/02/03/10/11/14; NFR-R04, security/ADR0007. Inputs are checked Actor,
page>=1 and limit1..100. Output is native Snapshot with exact int64 version; errors are safe domain errors.

**Implementation sequence:** define the InboxStore adapter/constructor in inbox_store.go. Implement ListOwned
and CountUnread first; use a read-only REPEATABLE READ transaction for the full snapshot. Apply
`recipient_id=actor.UserID` and exclude moderator_digest unless the verified Actor role is moderator/admin in
**every** rows/count/total query. Order created_at DESC,id DESC. Read recipient_state.version in that same
snapshot; no state row means a genuinely empty inbox/version0, not a write. Compute bounded page metadata;
check offset arithmetic before SQL. No network call and no receipt mutation in these read transactions.
Map reference content_id text to Reference.Subject without Number/float conversion. Shared policy tests are
available in internal/contracttest/inbox and internal/domain/auth; they are not your completed feature tests.

**Files/dependencies:** owned inbox_store.go/inbox_query_test.go/recipient_state*.go; reuse schema2
inbox_items, recipient_state, indexes inbox_ordered/inbox_unread and existing pgx pool/transaction conventions.
A01 can start after child Apply independently of Member 4 and Member 1. It does not require live producers.

**Tests/DoD:** own empty/multi-page/tied timestamps; user versus own moderator digest; foreign/staff invisible;
missing recipient; max int64 version/string subject; DB rollback/unavailable/cancel. Deterministically interleave
list with insert/read; all fields must correspond to one committed snapshot. Real isolation proof requires
separately authorized PostgreSQL tests, not a mocked sequence. Finish code/unit contract evidence now; keep
unproven SQL obligations explicit. Commit `feat(add-notification-inbox): A01 ...`, record exact sources/results
and follow common task evidence rules. Next A02/A03; if SQL window unavailable, continue mock handler tests.

## A02 — three thin REST adapters

**Business/requirements:** expose only the authenticated owner's inbox; NC-02 and API-01..05/10/11/14. Input,
output and error contract are the table above. No recipient lookup, role RPC, list side effect or new endpoint.

**Implementation sequence:** create List/Count/MarkRead use cases depending on InboxStore, shared revocations
and clock; Actor.Check occurs on each request, actor identity comes only from trusted middleware. Keep read
mutation delegated to A03. Create handler files for all three operations with strict query/body/path allowlists,
Native→REST projection and sanitized error mapping. In tests register handlers on an isolated Gin router only;
production registration is central. Use a local InboxStore fake to finish handler cases before A01/A03 SQL is ready.

**Files/dependencies:** application/usecase/inbox/{list,count,mark_read}*.go and handler/inbox/*.go/tests.
No edits to shared auth/middleware or production router. Depends on frozen port, not on live DB/UI/Realtime.

**Tests/DoD:** exact positive r1 examples plus anonymous/spoofed actor, missing/expired metadata, invalid role,
revocation unavailable, user_id override, repeated query, page0/limit101/empty/noninteger, bodyfalse/null/extra/
unknown/trailing JSON, invalid UUID, foreign/missing/hidden digest equality, dependency unavailable and safe
500. Assert no port mutation for invalid requests and no business data in errors/logs. Handler status/code,
Cache-Control and envelope must match draft. Commit/evidence A02 independently, then A03 or help review A04.

## A03 — idempotent read with a current response

**Business/requirements:** NC-02 concurrent retries and intervening mutation scenarios; API-04/05/12. The first
read_at is permanent; retry returns **current** count/version rather than the first request's stale response.

**Implementation sequence:** implement MarkReadOwned in inbox_read.go. Begin owning READ COMMITTED transaction;
lock the recipient_state row first. Read the target constrained by identical owner/role predicate. Missing,
foreign or hidden returns ErrNotFound without revealing existence. On first read only, write read_at once and
increment recipient_state.version in the same transaction. On an already-read item preserve read_at and do not
increment. Under that lock query current filtered unread_count/version, commit and return ReadState. All visible
writers use the same recipient lock; do not introduce an inverse lock order. Check context/DB errors and
rollback; lost COMMIT response is unavailable, never guessed success. A retry recovers the durable state.
Use schema2 immutability trigger, not an app-only promise. No delete/mark-unread/mark-all. Do not create a
missing foreign row or call another service while holding a transaction.

**Files/dependencies:** inbox_read*.go, own usecase mark_read tests. Requires A01 snapshot mapping and A02 shape;
can code/tests with doubles under DEV-READY; actual SQL run remains separately authorized.

**Tests/DoD:** first read/version+1; repeated read same timestamp/no extra bump; simultaneous two reads; insert
between read and retry returns newer version/count; other-item read races; row-lock wait sees latest committed
state; rollback leaves both read/version unchanged; invisible target404; expired actor causes no transaction;
cancel/timeout/uncertain commit recovered by retry. Do not claim passing SQL from the Foundation fixture alone.
Commit A03, send Member 4 exact output examples, then integrate A04 contract tests or document blocked A05.

## A04 coordination — implemented by Member 4

Freeze backend/UI exchange to REST r1, not a private alternative endpoint. Supply examples for list/count/read,
errors and the retry-after-version-change case. Member 4 may work against mocks without your server running.
Review UI commits only in their disjoint paths; import them without overwriting child accounting. Member 4
supplies its actual tests/source; you alone record A04 completion when its **whole** acceptance is met. Do not
mark complete while scoped-session integration/detail acceptance remains unproven.

## A05 — complete owning SQL, authorization and frontend conformance

**Assigned, not full DEV-READY authorization.** Requires F-READY/dependency satisfaction, A01–A04 and a fresh
explicit resource window. Objective: prove NC-02 behavior across real transactions/HTTP/UI, not only doubles.
Own inbox SQL tests in inbox*_live_test.go, handler tests and the backend-side acceptance report. Coordinate
Member 4's UI tests without changing UI files unilaterally. Baseline `SLICE=inbox` currently runs Foundation
suites: request central registration of your named feature SQL cases before claiming the command proves A05.
Do not edit/run the supervisor yourself or supply an arbitrary/remote DSN.

Prepare tests now: all races above, correct least-privilege identity, no direct foreign access, safe Problem
unavailable,40+ existing OpenAPI examples and all applicable API cases. Execute only after resource approval;
record actual fixture source/limits/cleanup, test-selection proof and non-skipped feature tests. No approval
for live Problem details is supplied: preserve that selective gate. Partial tests keep A05 unchecked; permitted
next work is test design, A04 contract review and evidence preparation, not gated infrastructure.

## A06 — child evidence and independent review

**Assigned; final acceptance gated.** Depends on all A01–A05 evidence, actual quick/full/strict contracts and
exact-head CI after host release, and required Foundation prerequisites. Own only your child progress/README/
evidence/record and the draft PR body. Include requirement→test table, exact tested ancestors, UI source IDs,
API revision/hash, allowed diff, actual skips and source/owner/resource blockers. Cross-tool review must use
an agent other than the implementation agent; human Gate2 is independent. No feature merge, staging/archive,
route activation or lifecycle publication is authorized. If A05/detail/session integration is blocked, publish
a partial checkpoint with those tasks unchecked instead of announcing Gate2 PASS.

## Commands and evidence discipline

After host release and applicable authorization:

```sh
GOTOOLCHAIN=go1.25.8 make test-notification-unit SLICE=inbox
# Once you have created the owned packages; these do not exist at the baseline.
(cd services/notification && GOTOOLCHAIN=go1.25.8 go test -race ./internal/application/usecase/inbox/... ./internal/adapter/inbound/http/handler/inbox/...)
# Filter your actual new repository test names; skips are not SQL acceptance.
(cd services/notification && GOTOOLCHAIN=go1.25.8 go test -race ./internal/adapter/outbound/persistence/postgres/... -run 'TestInbox|TestRead')
GOTOOLCHAIN=go1.25.8 make test-quick
GOTOOLCHAIN=go1.25.8 make test
openspec validate add-notification-inbox --strict --no-interactive
```

SQL only after **new** resource approval and reviewed feature selection:
`NOTIFICATION_FIXTURE_ALLOW=1 NOTIFICATION_RESOURCE_AUTH_REF=<actual-approved-reference> GOTOOLCHAIN=go1.25.8 make test-notification-db SLICE=inbox`.
The three make probes are baseline contracts, not substitutes for feature tests. Do not use validate-proposal.py
in Apply; permanent lifecycle/contract checks are in `make test-notification-contracts`.

For each completed task, first commit tested implementation; record actual evidence against that ancestor,
then use the existing [atomic checkbox/child-record procedure](README.md#task-evidence-and-final-gates).
Only you edit Inbox accounting (including A04); central alone edits program gate ledger. Normal pushes/draft
PR to develop, no force-push. Never tick based on assigned status, mocks standing in for real SQL or fixture plans.
If contracts are insufficient, attach a minimal failing example, keep that task unchecked, record the required
owner and continue the next permitted task. Do not wait for approval between successful in-scope tasks.
