# Member 1 — accountable Realtime owner

Paste this complete brief. As the strongest backend contributor you own `add-notification-realtime`, **C01–C06**.
Deliver ticket/stream lifecycle and durable cross-replica invalidation; preserve Auth and Submission behavior.
You own backend Realtime, not UI, inbox mutations, producers, shared auth or deployment.

## Authority, baseline and checkout

This assigns all six tasks. Independent child Gate1/explicit Apply remain **pending**: submit the
[Realtime Gate1 packet](gate1-realtime.md) and follow [one-time setup](README.md#one-time-child-start-then-unattended-progress).
After bounded approval, C01–C03 and C04 construction/deterministic tests may progress without per-task permission.
Full C04/C05/C06 acceptance requires the named Foundation/resource/measurement gates. M0-14 exclusive window
currently forbids **all new local builds/tests/fixtures/benchmarks**, including probes, until explicit release.

```sh
git fetch origin
git worktree list
git branch --list feature/add-notification-realtime
# Stop if branch/path exists. No resets or reuse of another person's worktree.
git worktree add -b feature/add-notification-realtime ../astracode-notification-realtime ba3a36e152b8cfcfe0026142f94ea280f544c0fb
```

The branch base ba3a36e152b8cfcfe0026142f94ea280f544c0fb contains DEV-READY approval and implementation ancestor
b058120a8845833122b91b5f9778e4873cd7ba8a (`implementation_base`). Do not adopt later R10 source. F-READY remains
unpublished. Pin REST `notification-rest-r1` SHA256
`84ee04e2ae59453a812d07790d13dc55fb8aa18552fc03c37c6899c5cc1f8340` and
[immutable interfaces/schema2 hashes](../dev-ready.json). Actual baseline21-success/3-skip CI and Foundation
SQL/probes do not establish feature acceptance.

Read AGENTS, your child [proposal](../../../../openspec/changes/add-notification-realtime/proposal.md),
[design](../../../../openspec/changes/add-notification-realtime/design.md), [tasks](../../../../openspec/changes/add-notification-realtime/tasks.md),
[NTF-RT01–03](../../../../openspec/changes/add-notification-realtime/specs/realtime-updates/spec.md),
[Actor/session policy](../authorization.md), [persistence](../persistence.md),
[sole REST r1](../../../../openspec/changes/integrate-notifications-core/contracts/notification.openapi.yaml),
[API cases](../../contracts/notification/api-cases.json), Accepted ADR0005/0007 (especially replica restriction).
Do not reread product documents during Apply.

## Files, interfaces and wire contract

Own new `services/notification/internal/application/usecase/realtime/`,
`internal/adapter/inbound/http/handler/realtime/`, `internal/adapter/outbound/stream/`,
`internal/adapter/outbound/persistence/postgres/revision*.go` and matching tests. Own child planning/progress,
`children/add-notification-realtime.json` and evidence under your child directory. Other source paths above
are relative to services/notification. No UI edits; give Member4 frame fixtures through your owned evidence.
Shared Actor/ticket/entity/ports/testkit, migrations, gateway, Submission, production router/config/container,
Makefile/harness/CI, AuthProvider/Header/AppShell and program ledger are central/other-owner files.

Reuse `auth.Tickets.Issue/Parse`, `auth.CheckOutput`, Actor.Check/Visible and original session fields; C01
wraps already implemented cryptographic primitives, it does not invent another JWT stack. Use
`outbound.RevisionReader.Snapshot(ctx,actor) (entity.Snapshot,error)`, native Clock/Revocations,
`entity.Snapshot`, `testkit.Clock/Revocations`, existing realtime contract probe. Shared request authority is
trusted HTTP Actor or verified ticket Actor; never raw X-User headers. Use native int64 in Go, exact decimal
version strings on the wire. No native RPC or Kafka consumer is required for this child.

Two owned operations: POST `/api/v1/notifications/events/ticket` (issueMyNotificationStreamTicket, authenticated,
empty body) returns standard200/20000 envelope `{ticket,expires_at}` with no-store. GET
`/events/notifications?ticket=...` (streamMyNotificationChanges) uses only Notification ticket authorization,
no owner filter. Before headers use r1 safe400/401/403/429/500/503 mappings; post-headers errors close/release,
not a second JSON response. SSE has `text/event-stream`, no-cache/no-transform, X-Accel-Buffering:no, Origin
allowlist/Vary per r1, retry3000ms, heartbeat15s. Initial `notification.snapshot` carries `{version,unread_count}`;
`notification.changed` carries `{version}` only; id=version, **not replay**. No content, IDs of other owners,
tickets or full URL in telemetry. Production route/timeout/ingress activation stays central and disabled.

## C01 — session-bound tickets

**Objective/requirements:** NTF-RT01, API-06/07/10/13/14. Ticket issuance cannot extend original JWT authority.
**Sequence/input/output:** build issue use case/HTTP wrapper around shared Tickets, validated trusted Actor,
clock and revocation port. exp=min(now+60s,session_exp), original session_iat/session_exp and verified role retained.
Validate ticket admission with shared Parse; no caller-selected key/algorithm/purpose. Empty-body only and no
user_id; response is r1 envelope. No inbox mutation. New stream must be admitted before ticket.exp; an admitted
stream can outlive ticket expiry only up to original session expiry and five-minute connection cap.
**Ownership/dependencies:** realtime/ticket*.go and handler/realtime/ticket*.go/tests, frozen Foundation only.
**Tests/DoD:** owned positive, original exp<60s, missing/malformed/untrusted metadata, expired/revoked/forged/
wrong-purpose/owner/key, cutoff between originaliat and ticketiat, unavailable revocation, old/new role tokens.
Preserve accepted Auth refresh-role semantics; do not add current-role RPC or infer instant demotion.
Actual pass evidence+commit `feat(add-notification-realtime): C01 ...`; next C02/C03. Shared contract change
requires central review, never an ad hoc primitive edit.

## C02 — coherent snapshots and bounded durable polling

**Objective:** NTF-RT02, NC-02 shared visibility boundary, API-08/10/11/14. Observe committed state across
replicas without a new Kafka fact, Redis Pub/Sub guarantee or dependency on Member2's unmerged code.
**Sequence:** implement RevisionReader using one read-only REPEATABLE READ owner-filtered snapshot of
recipient_state.version+unread rows. Missing recipient row yields version0/count0. Exact Actor.Visible predicate
matches REST (ordinary own rows; digest only owned moderator/admin). A private version polling hub uses one
poll per distinct active owner per replica, bounded coalescing and cancellation. Snapshot/count depends also
on role/session scope; do not share a cached moderator unread count with a User connection for the same UUID.
Use a fixed/injected clock and reader, not an unbounded goroutine/query per browser. Defaults from reviewed
design:2s poll,100 connections/replica,3/owner,4 concurrent read batches,100 active owners/batch; test these as
local bounds, not managed sizing. Multiple connections of different token roles retain per-subscriber policy.
**Files:** postgres/revision*.go, outbound/stream/poll*.go, usecase/realtime/snapshot*.go/tests. No inbox SQL
writer or shared migration. Inputs Actor/subscription; outputs native coherent Snapshot or unavailable.
**Tests/DoD:** committed remote change observed, rollback no change, absent/empty, digest role isolation,
coalescing and maxint64, DB failure/cancel, many tabs one owner bounded polling, two owners no disclosure.
Fake reader tests do not prove real PostgreSQL isolation/latency. Finish local code; actual SQL later needs
resource gate. Next C03/C04; do not hold for Member2 backend or a deployed Contest service.

## C03 — bounded SSE, fresh output authorization and cleanup

**Objective:** NTF-RT01/03, API-07/09/10/13/14, metadata privacy and bounded resources.
**Sequence:** validate query/ticket/Origin and capacity before stream headers; subscribe to scoped hub and
send current coherent snapshot. Check Actor/revocation/expiry after each blocking snapshot/pause and immediately
before private output/heartbeat using shared CheckOutput. Close at min(admittedAt+5min,session_exp); ticket.exp
is admission bound, not ongoing renewed authority. Flush setup/frames/heartbeat; implement bounded write/
cancel handling and latest-only pending version. Defer release on all exits, no unbounded channel/queue.
Reject foreign nonempty Origin, allow absent/matching only subject to authentication. Never loop on expired
session or retry an output after authority is lost. Do not pass HTTP request context into a global orphan worker.
**Files/dependencies:** handler/realtime/stream*.go and outbound/stream/subscription*.go/tests; C01/C02.
**Errors:** invalid admission→r1 mapped safe error; overload429 before headers; dependency unavailable503 before
headers; after headers disconnect without more data and release slots. No raw ticket/request URL in errors.
**Tests/DoD:** revoked during DB read, outage at heartbeat, wall-clock pause past session expiry,5min cap,
origin/slot limits, disconnect/cancel/write or flush failure, slow client/latest-only, no goroutine/ticker leak,
role transition without/with cutoff, no private output after failed check. Unit/fake tests after host release;
physical resource/replica acceptance remains later. Commit/evidence, proceed C04 or blocked C05 test planning.

## C04 — reconnect and two-replica fixture construction

**Objective:** NTF-RT02 current state repairs missed signals, no Last-Event-ID replay promise. Inputs old or
missing event ID and durable current state→fresh filtered snapshot, then latest-only changes.
**Sequence/files:** create isolated fixtures in your realtime owned test directories; two independent hubs/
handlers sharing a deterministic reader, no shared memory wakeup assumption. Simulate commit on the other
replica, disconnect/missed version, reconnect with old ID, rollback and slow subscriber. Supply r1 frame fixtures
to Member4; do not edit UI tests. Build a separate opt-in real two-instance/owning-DB fixture plan/source for
later centrally coordinated registration; no unmanaged runner or container execution now.
**Tests/DoD:** deterministic repair and scope isolation, no extra inbox effect on reconnect, absent/future/old
Last-Event-ID cannot select history/owner, cancel cleanup and version monotonicity. DEV-READY covers fixture
source/deterministic work; actual SQL/two-replica measurement needs F-READY/resource authorization. Keep C04
unchecked if those required cases remain unproven. Next C05 preparation or C01–C03 refinements.

## C05 — authorization and concurrency acceptance

**Assigned; full execution needs F-READY and a fresh authorized resource window.** Implement own realtime
unit/SQL tests for all actor/ticket role/cutoff transitions, snapshot coherence, polling bounds, owner mismatch,
paused output and coalescing/races. Central harness owner must register new `revision*_live_test.go` selectors:
baseline `SLICE=realtime` runs Foundation suites, not automatically your feature cases. Demonstrate non-skipped
feature tests and actual transaction/isolation behavior. Test old claims remain old after demotion without
cutoff; revocation uses original sessioniat and fails closed unavailable. No Auth policy redesign. DoD requires
real SQL/resource/source/cleanup evidence; partial local tests cannot complete C05. Continue fixture/evidence
preparation if blocked, not unapproved deployment or new resource use.

## C06 — measured visibility/resource evidence and independent Gate2

**Assigned; final acceptance gated.** Depends on C01–C05, exact-head CI and authorized actual two-replica
measurement. Record number of owners/connections, DB polling load, event-to-visibility p95<=10s, cleanup,
slow-client memory bounds and source/test method. Mock clock timings are not performance evidence. Own child
README/progress/evidence/task record and one draft PR to develop. Include scenario→test/source/results,
contract pins, actual vs skipped runs, no Submission changes and all external/platform/activation gates.
Independent cross-tool/human Gate2 follows completed acceptance; no self-review. No managed multiple replicas,
public route, feature merge/staging/archive/deployment/activation or Azure permission is granted. If blocked,
publish partial checkpoint with tasks unchecked rather than a false completed Gate2 packet.

## Commands and unattended continuation

After host release and relevant approval:

```sh
GOTOOLCHAIN=go1.25.8 make test-notification-unit SLICE=realtime
# After owned directories exist:
(cd services/notification && GOTOOLCHAIN=go1.25.8 go test -race ./internal/application/usecase/realtime/... ./internal/adapter/inbound/http/handler/realtime/... ./internal/adapter/outbound/stream/...)
(cd services/notification && GOTOOLCHAIN=go1.25.8 go test -race ./internal/adapter/outbound/persistence/postgres/... -run 'TestRealtime|TestRevision')
GOTOOLCHAIN=go1.25.8 make test-notification-contracts
GOTOOLCHAIN=go1.25.8 make test-quick
GOTOOLCHAIN=go1.25.8 make test
openspec validate add-notification-realtime --strict --no-interactive
```

New approved SQL window/registration only:
`NOTIFICATION_FIXTURE_ALLOW=1 NOTIFICATION_RESOURCE_AUTH_REF=<actual-reference> GOTOOLCHAIN=go1.25.8 make test-notification-db SLICE=realtime`.
Do not run any now; no previous resource window is reusable. Definition of Done for every task is its behavior,
required positive/negative/concurrency evidence, owned diff, safe disabled integration and source-specific records.
Commit source first, evidence against that ancestor second; use [atomic task recording](README.md#task-evidence-and-final-gates).
Central owns gate/lifecycle ledger, you own only your child checkboxes/progress/JSON. Continue next permitted
task without repeated approval; any changed shared signature/security policy or insufficient contract is a
minimal failing-case escalation. Record blocker in own progress and continue independent work. No force-push.
