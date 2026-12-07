# Member 4 — dedicated UI contributor, A04

Paste this complete brief. You implement **A04** inside the Inbox child `add-notification-inbox`.
**Member 2 is the single accountable Inbox owner** and owns A01–A03/A05–A06, task accounting and the child PR.
You own UI source/tests only. No new Notification child, fourth feature PR, backend edits or shared-shell takeover.

## Authority, start and collaboration

Assignment is approved; Inbox's independent Gate1/explicit bounded Apply is **pending**. The
[Inbox Gate1 packet](gate1-inbox.md) covers both backend and your disjoint UI scope. After that one-time approval,
A04 isolated module/mocks are DEV-READY eligible without repeated task permission. Real Problem detail and
shared credential-generation/shell wiring remain gated. M0-14's current exclusive window prohibits all new
local builds/tests/fixtures, including npm test/typecheck/dev server, until the Orchestrator releases it.
Reading/editing and ordinary Git may proceed.

```sh
git fetch origin
git worktree list
git branch --list task/add-notification-inbox-a04-ui
# Stop if an existing branch/path belongs to someone; never overwrite it.
git worktree add -b task/add-notification-inbox-a04-ui ../astracode-notification-inbox-ui ba3a36e152b8cfcfe0026142f94ea280f544c0fb
```

Use that exact branch base; implementation ancestor is b058120a8845833122b91b5f9778e4873cd7ba8a. Frozen
schema/interfaces and actual Foundation evidence are in [DEV-READY manifest](../dev-ready.json); F-READY is
unpublished. Read root AGENTS, Inbox [proposal](../../../../openspec/changes/add-notification-inbox/proposal.md),
[design](../../../../openspec/changes/add-notification-inbox/design.md), [tasks](../../../../openspec/changes/add-notification-inbox/tasks.md),
[NC-02](../../../../openspec/changes/add-notification-inbox/specs/notification/spec.md),
[shared authorization](../authorization.md), [contract policy](../../contracts/notification/contract-management.md),
[API cases](../../contracts/notification/api-cases.json) and the sole
[REST r1](../../../../openspec/changes/integrate-notifications-core/contracts/notification.openapi.yaml).
Do not reconstruct chat history or read product docs during Apply.

REST revision `notification-rest-r1`, SHA256
`84ee04e2ae59453a812d07790d13dc55fb8aa18552fc03c37c6899c5cc1f8340`.
Use existing `website/src/lib/api.ts` exports apiRequest/buildApiUrl/ApiError/NetworkError, existing AuthProvider
and Vitest/TypeScript conventions. Authentication uses HttpOnly cookies: never copy a JWT into localStorage,
read its payload for authority or add an auth framework. Node22 recommended; no new UI dependency without
review. Base module probes and tests already exist; no live service or Azure is needed for UI mocks.

## Exact ownership and single-PR integration

Own only new `website/src/features/notifications/{api,types,state,Inbox,Badge,detail}.*` and local UI helper/test
files inside that feature directory; isolated stream-client adapter may be `stream.ts` there if needed for A04.
Own `website/tests/notifications-*.test.*`. Choose TS/TSX as appropriate; names describe feature-local modules,
not pre-existing files. Backend Member2 owns all Notification Go, child progress/tasks/record and PR evidence.
Member1 owns backend SSE; coordinate r1 frame fixtures, not website edits.

Do not edit Header.tsx, AppShell.tsx, AuthProvider.tsx, lib/api.ts/types.ts, submission-stream.ts, global layout/
styles, Envoy/router/config/CI, migrations/proto/contracts, program ledger or any Go file. An eventual
`website/src/app/notifications/page.tsx` integration belongs to A04 coordination but is **not** an immediate
DEV-READY route: prepare the isolated page component under features; central owner must review/permit actual
route/shell/provider wiring later. Do not publish an active page or bell route while features remain disabled.

Use your own UI worktree/branch. Send Member2 exact commits, owned diff, tests/results and remaining gates;
Member2 reviews and cherry-picks those UI-only commits into `feature/add-notification-inbox`, then requests
independent review on the **single** Inbox draft PR targeting develop. Do not push directly to their branch,
edit child checkboxes or add a conflicting develop-targeting feature PR. You may continue UI commits while
backend is unavailable; reconcile only your own files. Normal commits/pushes, no force-push.

## A04 objective and behavior

**Business:** NC-02 owned inbox/read lifecycle plus API-12/14 stale-state safety. F-21 moderation references
must lead only to an authorized Problem read, never copied historical comments in Notification. Display safe
controlled templates, unread badge and read state; no preferences/delete/mark-all/mark-unread/social features.
Member2 supplies backend r1 examples; mocks let you implement independently.

**Inputs/outputs:** three REST operations use existing `{status,code,msg,data}` envelope:
GET `/api/v1/notifications?page=1&limit=20`→items/page/limit/total/total_pages/unread_count/version;
GET `/api/v1/notifications/unread-count`→unread_count/version;
PATCH `/api/v1/notifications/{uuid}/read`, body only `{is_read:true}`→id/first read_at/current unread_count/version.
No recipient query or caller role. Page>=1, limit<=100. Notification UUID canonical; reference.subject remains
an exact string (problem IDs may exceed2^53); no Number conversion. Version is a nonnegative signed-int64
**decimal string**. Compare exactly, e.g. validated BigInt, not lexicographic or Number.

Use existing HTTP error behavior: malformed query400/40000, read body400/40001, ID400/40002;
401 session expired/invalid,403 forbidden,404 missing/foreign/invisible,429 bounded overload,503 unavailable,
500 safe internal. Gateway may return non-JSON/empty errors; use HTTP status first. Unavailable is not empty
inbox. No SQL errors, bearer tickets, raw payloads/comments or premium details in console/telemetry. All private
state is memory-scoped; no persistent comment/ticket cache.

**Implementation sequence (one A04 task):**

1. Create feature-local response types matching r1 exactly, including safe discriminated reference types.
   Wrap existing apiRequest for the three operations, passing AbortSignal and exact body/query. Supply
   canRetry bound to the captured credential scope so an automatic refresh/replay cannot cross a scope
   change; response-discard logic alone is insufficient. Do not edit
   shared api.ts or regenerate OpenAPI. Add fixture validation examples owned by the feature, not a second
   authoritative OpenAPI document. Handle malformed/non-JSON rejection safely; no silent empty success.
2. Build a state/reducer boundary accepting an **opaque credential-scope generation** plus owner/role identity
   supplied by an integration adapter, never an inferred JWT. Existing AuthProvider does **not** currently
   expose a complete credential-generation field. Inject deterministic scope in tests; central must supply the
   reviewed live signal before claiming same-user refresh/logout integration complete. Do not guess an
   AuthProvider.sessionVersion property or silently treat userID alone as sufficient.
3. Maintain a version high-watermark per scope. Every in-flight request captures its issuing scope; ignore
   old-scope replies even if version is higher. For the same scope ignore lower versions, accept matching/new
   coherent replies; equal-version contradictory values are a visible contract error, not arbitrary merging.
   Associate pages with query/request generation too, so a late page1 cannot replace a newly selected page2.
4. Build loading, owned empty, populated, error/unavailable and read-pending states. Order as server returns
   created_at DESC,id DESC; deduplicate UUIDs when paging/invalidation shifts boundaries. Never auto-read on
   list/render. Mark read idempotently, use returned authoritative count/version and first read_at; no blind
   count decrement. If an older read reply arrives after a newer snapshot, do not regress badge or rows.
5. Add optional injected invalidation subscription. SSE contract has initial notification.snapshot
   `{version,unread_count}` and changed `{version}`; changed triggers authoritative fetch, not a locally invented
   row. Close/cancel/clear items/count/version/ticket/stream on logout, scope/role/user switch and unmount.
   Last-Event-ID does not promise replay. Reconnect obtains current state; avoid unbounded reconnect loops.
   Member1 supplies server conformance; no real stream is required to test your state machine.
6. Render generic controlled notice templates for precheck_failed, moderation_approved/changes_requested/
   rejected, moderator_digest and contest_starting_soon. Render only allowed safe reference fields and counts;
   no arbitrary HTML, event-derived external URLs or content enrichment. Use an injected allowlisted internal
   detail navigation/read boundary. Problem's `problem-moderation.openapi.yaml` is **proposed cross-owner**,
   not a live approved endpoint: do not call a guessed route. With no approved adapter, show safe unavailable
   detail while keeping the inbox notice. Never bypass authorization or cache a past successful comment across
   ownership/session changes. Staff status grants no inbox ownership override.
7. Send the component/API/state tests and positive/negative examples to Member2. Supply an integration note
   specifying required credential-scope signal, callback boundary and gated page/shell/detail operations.
   No shared frontend edits needed to finish the isolated source portion.

## Required tests and A04 Definition of Done

Use current Vitest conventions and synthetic fixtures (existing package lacks a general new testing framework;
do not assume additional packages). Test positive own list/empty/pagination, unread badge, first and repeated
read; loading/error/retry; detail unavailable and denied preserving notice; latest-only invalidation/reconnect.
Test malformed/empty gateway error, unknown envelope/code, exact subject>2^53 and version up to int64max,
forbidden/expired session, no staff foreign access, unsafe URL/HTML rejected, no private fields in logs/storage.

Concurrency tests: replyversion2 afterversion3 ignored; read1 response after insertversion3; two read responses
retain first read_at/no double decrement; old user/session version999 cannot overwrite new user's version1;
same-user credential generation changes clear/cancel; role changes/digest visibility; equal-version
contradiction flagged; overlapping page requests; unmount/abort/late SSE closes and does not update state.
Unit mocks are not actual gateway, Problem authorization or cross-replica evidence.

A04 whole acceptance requires scope-safe UI behavior and its reviewed integration boundaries/tests, owned diff,
source-specific evidence and Member2's accounting. Isolated code may be submitted while real credential-scope/
detail/public integration is gated; keep unfinished criteria explicit and A04 unchecked until all actual task
criteria pass. Member2 handles A05 joint SQL/HTTP acceptance and A06 final evidence. Your own source receipt
must identify precisely what your tests did and did not verify.

## Commands, commits and blockers

After host release and child Apply (not now):

```sh
cd website
npm run typecheck
npm test -- notifications
# Run lint on your actual new owned files using the existing ESLint setup.
# Full child quick/full checks and hosted CI are coordinated by Member2.
```

`GOTOOLCHAIN=go1.25.8 make test-notification-unit SLICE=inbox` is an existing Foundation probe if needed;
it does not prove your UI. No npm dev server/container/full stack or resource test during the exclusive window.
No SQL/Kafka/replica fixture without a separate explicit resource window; no production dependencies or Azure.

Commit `feat(add-notification-inbox): A04 ...`, include new-file list, REST r1 pin, exact command/result/source
and remaining gates in your handoff to Member2. Do not fabricate a pass while tests are held/skipped. Member2
alone commits A04 checkbox and child evidence JSON atomically after verified acceptance. Provide reviewed UI
commit IDs and remain available for ordinary file-scoped reconciliation, not approvals after each substep.

If blocked, send the minimal failing fixture/contract line to Member2 and central owner; Member2 summarizes the
child blocker in its progress.md. Record your own exact blocker/next permitted substep in
`docs/architecture/notification/evidence/add-notification-inbox/a04/progress.md` (under40lines); this is a
subtask note, not a second child lifecycle/task authority. Continue another permitted A04 substep (types/state/mocks/render/error tests),
never invent a backend contract. No feature merge/staging/archive/deployment/activation/protection bypass.
