# Member 3 — Moderation and Digest backend owner

Paste this whole document as your brief. You are the one accountable owner of `add-moderation-notifications`,
**B01–B07**. Implement the author's safe outcome notices first; build digest policy logic using deterministic
ports next. You do not implement Problem/Auth servers, detail retrieval, SMTP, Contest or any other child.

## Authority and checkout

Assignment is recorded; your independent child Gate1 and explicit Apply are **pending**. Read the
[Gate1 packet](gate1-moderation.md) and [one-time central setup](README.md#one-time-child-start-then-unattended-progress).
Once approved, proceed autonomously within B01/B02 and B03/B05 logic against internal doubles. No per-task
approval is needed. B04 and full B03/B05/B06/B07 acceptance have gates below. M0-14 currently owns the host:
**no new local builds/tests/fixtures/benchmarks or lock reservation until release**, even for unit tests.

```sh
git fetch origin
git worktree list
git branch --list feature/add-moderation-notifications
# Stop if either branch or directory exists; never replace it.
git worktree add -b feature/add-moderation-notifications ../astracode-moderation-notifications ba3a36e152b8cfcfe0026142f94ea280f544c0fb
```

Baseline ba3a36e152b8cfcfe0026142f94ea280f544c0fb contains approved DEV-READY and ancestor
b058120a8845833122b91b5f9778e4873cd7ba8a (`implementation_base`). Do not copy later R10 implementation.
F-READY unpublished. Frozen schema2/interface hashes: [manifest](../dev-ready.json). REST r1 hash
`84ee04e2ae59453a812d07790d13dc55fb8aa18552fc03c37c6899c5cc1f8340` is unchanged, but you own no REST endpoint.
The baseline has actual Foundation SQL/probe/CI evidence, not completed moderation/digest acceptance.

Read root AGENTS, your child [proposal](../../../../openspec/changes/add-moderation-notifications/proposal.md),
[design](../../../../openspec/changes/add-moderation-notifications/design.md), [tasks](../../../../openspec/changes/add-moderation-notifications/tasks.md),
[NC-03/04](../../../../openspec/changes/add-moderation-notifications/specs/notification/spec.md),
[design digest/concurrency](../design.md), [persistence](../persistence.md), [Actor](../authorization.md),
[event integration](../../contracts/notification/README.md#event-integration),
[event registry](../../contracts/events/registry.json), Accepted ADR0005/0007/0011 and Proposed ADR0015.
Use these committed requirements; do not invent business policy or reread product documents during Apply.

## Exclusive files and architecture

Own new `services/notification/internal/application/usecase/moderation/` and `digest/`,
`internal/adapter/inbound/kafka/moderation*.go`,
`internal/adapter/outbound/persistence/postgres/moderation*.go` and `digest*.go`, plus matching owned tests.
After B04 owner/generation approval only, own `internal/adapter/outbound/auth/digest_directory*.go` and
`internal/adapter/outbound/problem/review_counts*.go`. Own your child proposal/design/tasks/progress,
exclusive `children/add-moderation-notifications.json` and feature evidence directory. Other paths are relative
to services/notification. Put any feature-private digest interfaces beside your usecase, clearly private; no
new shared wire/type contract is authorized. Do not edit shared ports/entities/testkit/Actor, migrations,
postgres/transaction.go/schema.go, Kafka/base, CI/harness, proto/generated output, router/config/container,
Auth/Problem runtime, UI or the central ledger. Request central allocation/review for shared changes.

No public handler is needed. Kafka adapter decodes a broker record, selects supported feature handling and
passes typed facts to a use case; it never embeds SQL or acknowledges records directly. Use case maps facts,
plans effects and orchestrates owned ports. Repository/EffectWriter performs only SQL within the owning
transaction; it never calls RPC, starts goroutines or commits its caller's transaction. Scheduler orchestration
and RPC calls are outside inbox-effect transactions. This makes failures/retry boundaries reviewable.

Existing interfaces/values to reuse:

- `base.NewDecoder`/Decode and Result.Category/Fact/Data; selected event fields are already validated losslessly.
- `outbound.EffectUnitOfWork.ApplyFactOnce(ctx, Fact, []Effect, Disposition)` and RecordDisposition;
  `postgres.Store{Pool,Writer}` and EffectWriter.WriteSQL(ctx,pgx.Tx,Effect).
- `entity.Fact/Effect/Reference`, `CountsSnapshot`, `RecipientPage`, Clock;
  `outbound.ReviewCountsReader.Snapshot(ctx, requestUUID, dueAt)` and
  `DigestRecipientDirectory.ListSnapshot(ctx, requestUUID, snapshotUUID, dueAt, pageToken)`.
- `base.Frontier.Observe/Durable/Acknowledge/Revoke`, one bound claim generation per partition. Never call
  Sarama MarkMessage yourself on a later completed record; only a durable contiguous observed prefix advances.
- `testkit.Clock/Revocations/MemoryTransactions/RPC`, EventAssets/EventRecord, existing moderation probe.
  Extend fixtures locally in your owned tests; shared testkit changes need central review.

## B01 — map immutable author facts into controlled notices

**Objective/requirements:** NC-03 and F-21 author outcomes/failed pre-check; no comments/diagnostics/content.
Exactly two accepted types from `astracode/problem-service`, topic `astracode.problem.events`, key=subject;
both problem and quiz share content-review cohort. Reuse their accepted JSON files under contracts/events;
never create a replacement schema or consume all14 types.

**Input/output:** accepted pre-check Fact + known Data `{user_id,review_id,content_kind,content_id,outcome}`:
failed→PrecheckFailed; passed/system_error→no failure notice. Accepted moderation Fact adds decision_id and
decision approved/changes_requested/rejected→the corresponding entity.Kind; rejected carries required controlled
reason_category. Recipient is payload.user_id, never staff/directory. Reference retains content_kind,
Fact.Subject exactly as text, review/decision UUIDs/category. No reason/comment, premium title, arbitrary URL
or event JSON in persistence/telemetry. Unselected types cause no effect. Output is a typed declarative Effect
plan, not an already persisted row or a network send.

**Sequence/files:** write pure mapping in usecase/moderation/map*.go; validate typed extraction without float64;
add synthetic table cases first, then map to native Effect/Reference. Fact ID is `(source,id)`; do not substitute
Kafka position/publication ID or infer current history from arrival time. A distinct review decision is another
historical notice; do not overwrite the older outcome. Failed precheck has no invented decision_id.

**Tests/DoD:** problem numeric ID>2^53 and maxint64 subject exact; quiz UUID; all3decisions, required rejection
category; failed versus passed/system_error; unknown optional fields; routing/malformed/unsupported delegated
to shared decoder; no raw text/PII in output/logs. No DB/server/resource dependency for deterministic tests after
host release. Commit `feat(add-moderation-notifications): B01 ...`; evidence cites source and tests. Next B02;
while source contracts unavailable, B03/B05 logic is still permitted after child Apply.

## B02 — atomic effects, receipts and durable partition frontier

**Objective/requirements:** NC-03 plus preserved Foundation effect invariant/NFR-R04: redelivery, version
replay and concurrent consumers never create an extra effect. Consumer offset cannot cover an unresolved
observed earlier record. Full actual transaction behavior needs later authorized SQL proof.

**Sequence:** feature adapter observes each record with the shared Frontier generation, decodes/maps B01,
then calls ApplyFactOnce with category completed and the raw record digest/position. Accepted passed/system_error
can durably record an empty effect plan; do not produce a notice. Malformed/unsupported/unselected/routing
mismatch use the existing sanitized RecordDisposition path, no successful business dedup marker. A successful
commit is the only reason to call Durable. DB failure keeps offset unresolved; rebalance cancellation/fencing
prevents stale generation acknowledgement. Default serial per partition avoids unnecessary concurrency.

Implement a feature-owned EffectWriter for moderation inbox insertion. The Foundation Store already inserts
fact/effect receipts and locks recipient_state in ordered recipient UUID order. Writer validates in_app and
moderation Kind, inserts the matching inbox origin/target/recipient/reference and increments version within
that same transaction. Bind validated Fact metadata immutably for each call if needed by the writer; never a
shared mutable lastFact across goroutines. Do not call the InboxStore MarkRead, commit separately, or start a
second transaction. Honor schema2 deferred matching-target constraints; independent moderation files avoid
a dependency on Member 2's unmerged inbox reader. Runtime composition remains off/central.

**Errors/gaps:** same identity+same canonical known fields returns existing; same identity+conflicting known
fields returns ErrConflict, no overwrite/no new effects. Schema2 has no `conflict` disposition category. Do
not invent one, store raw Kafka data, or label success to move the frontier. Keep that record unresolved,
record safe source/position/category for the contract owner and require reviewed quarantine/disposition
mapping before completing that handling. No later observed record in that partition may bypass it; other
partitions/independent tests can continue. Correlation is copied only from validated provenance.

**Files/tests/DoD:** usecase/moderation/apply*.go, kafka/moderation*.go, postgres/moderation_writer*.go and tests.
Duplicate simultaneous20facts, replay after commit-before-ack, conflicting fact rollback, injected writer/commit
failure, empty-effect success, unsupported-first replay, later record completed before earlier, numeric offset
gaps and rebalance generation. Mock transaction tests prove usecase orchestration only; real SQL/FK/version/
rollback and broker acceptance need explicit later authorization. Commit partial work honestly; no tick while
required conflict disposition/actual transaction acceptance is missing. Next B03/B05 deterministic logic.

## B03 — daily scheduling and dedicated advisory-lock policy

**Objective/requirements:** NC-04/Accepted ADR0007:09:00 Asia/Ho_Chi_Minh, same-day recovery only in
[09:00,09:15), no new attempts at/after09:15, no historical daily backlog. Auth active/nonsuspended
Moderator/Admin and Problem Pending+claimed-undecided remain owner-specific review gates, not your inference.

**Sequence:** first pure due-date/cutoff calculation with injected Clock and tests around UTC/local midnight.
Use a **feature-private** lock/session port for deterministic orchestration; real adapter must dedicate one
PostgreSQL session and nonblocking session advisory lock for digest-kind/localdate, not a pooled lock returned
while work continues. Lock loss cancels RPC/admission and fences further writes; reacquisition needs a new
reviewed persisted run binding. Do not launch workers from production composition.

**Inputs/errors:** time and daily kind→eligible run or no work; unavailable lock/count source is deferral within
window, not zero. Pre09:00 waits, post09:15 only read-only committed recovery, yesterday never catch-up. No
network call inside per-recipient effect transaction. Existing schema2 lacks explicit digest run-generation
and some snapshot request/expiry columns: record central schema/port mapping blocker before persistent fencing;
do not edit migrations or silently store these fields in scan_position. Local policy/doubles may continue.

**Tests/DoD:**08:59:59,09:00,09:14:59,exact09:15; UTC boundary; two controllers only one lock owner; lock/session
loss while RPC or effect paused, restart/reacquisition; count error versus zero. Real dedicated-session lock
and durable cutoff proofs require F-READY, approved shared helper/mapping and a separate SQL window. DEV-READY
permits pure logic only. Own digest/schedule*.go/tests and later digest_lock*.go; commit with explicit partial
status. Next B05 logic, B01/B02 refinements or B04 review preparation, never unapproved clients.

## B04 — approved native generation and count/directory adapters

**Assigned and externally gated.** Requires F-READY/approved child scope plus actual ADR0015 independent
architecture/Auth acceptance, exact Auth directory and Problem count/queue/native/security approvals and
central generation coordination. Draft protobufs are not approved runtime interfaces; existing public Auth
lookup is not a directory. Do not generate, import or implement these wire adapters early.

After review: central owner promotes only approved native sets; use pinned CONTRACT_SET=digest-directory
and digest-counts tooling/checks before adapters. Auth owns ListDigestRecipients, Problem owns
GetWaitingReviewCounts; Notification owns clients only. Use native UUID/int64/Timestamp, certificate verification
and method-scoped Notification service identity; no cross-service SQL. 2s/call,3calls/5s operation and daily
cutoff, bounded page/batch budgets, stable request/snapshot/page bindings. No names/emails. Failed/unavailable
counts differ from zero; unknown/expired/incomplete/mismatched snapshots fail closed, no population replacement.

Own auth/digest_directory*.go and problem/review_counts*.go/tests only after those gates. Positive complete
pages, same-ID lost reply recovery, empty complete set, expiry, wrong caller/mTLS, page mismatch/loop/budget,
int64 count precision and unavailable must be tested. Real server/security evidence is separate from doubles.
DoD requires approved source/generation hashes plus adapter tests and owner conformance, not a draft descriptor.
If blocked, record exactly which approval is missing and continue B01/B02 or B03/B05 internal logic.

## B05 — frozen snapshots and restartable daily fanout

**Objective:** NC-04 nonzero/zero/unavailable and partial-restart/cutoff scenarios. Inputs are successful
CountsSnapshot and a COMPLETE same-generation RecipientPage sequence; output is count-only in_app daily
notices and durable progress, no Kafka fact invented for local jobs.

**Sequence:** model policy against local private storage double first. Persist/recover the first successful
count snapshot (both counts<=2^53−1). Both zero closes the date without effects. Nonzero freezes successful
count evidence and fully completed Auth recipient snapshot before effects. Never mark partial directory
complete, replace an expired snapshot silently or reinterpret outage as0. Request/expiry/run identity durability
requires the reviewed central schema mapping flagged in B03; do not invent absent columns.

For each eligible frozen recipient use one owning transaction: lock daily/run evidence and recipient_state in
reviewed order, check lock/run/cutoff authority, insert unique `(batch_date,recipient_id)` digest recipient,
matching inbox target/origin with safe counts/date, increment recipient version exactly once, mark recipient
committed, commit strictly before cutoff. No event/effect receipt for a local digest; preserve schema2 matching
digest target FK. Repeated recipient returns existing committed effect. No remote calls inside transaction.
First inbox row IDs/scan evidence remain recoverable, not newly random for every retry.

**Uncertainty:** lost COMMIT reply means recovering, not absence. Resolve/fence old primary transaction before
proving committed/rolledback. After cutoff recover existing commits only; never create missing effects or
start retries. A transaction beginning before cutoff is not commit-before-cutoff proof. Strict helper/physical
proof is central and pending; keep persistent effects disabled/unaccepted if safe commit bounds are unavailable.
A proven late commit is visible policy violation, not permission to delete/reissue.

Own usecase/digest/fanout*.go, postgres/digest*.go and tests. Positives frozen nonzero fanout and empty complete
directory; negatives partial/expired/mixed pages, count overflow/failure, forged changed snapshot; concurrency
two controllers, duplicate recipients, partial restart, lock loss, exact cutoff/in-flight commit/uncertain reply.
DoD needs actual unique/rollback/locking SQL plus owner snapshot/cutoff proof. DEV-READY covers logic/doubles
only. While persistence is blocked, prepare B06 cases/evidence without claiming B05 complete.

## B06 — privacy and real owning-database acceptance

**Assigned, gated by F-READY, implemented features and a fresh resource authorization.** Own feature SQL tests
in moderation*_live_test.go/digest*_live_test.go; central harness owner registers their selectors. Baseline
`SLICE=moderation` runs Foundation tests, not automatic evidence for your new cases. Show the real test names
were executed non-skipped. Test atomic receipts/effects/version, all duplicate/conflict/offset paths, daily
recipient uniqueness, lock loss, immutable snapshots, cutoff/rollback/uncertain recovery and least privilege.
Use capture tests to prove no comment/diagnostics/address/premium text/raw payload in storage/logs/metrics.
RPC doubles are not owner queue/population/security acceptance. No SQL window is inherited. If unavailable,
leave B06 unchecked and continue documentation/tests that do not need resources.

## B07 — checkpoint evidence and child Gate2 request

**Assigned, acceptance gated.** Compile NC-03/04 scenario→test/source/results, approved contract hashes, all
B01–B06 actual evidence and current source limitations. Own child progress (<40lines), evidence, task JSON and
one draft PR to develop. Real producers (M1-07/M1-08/M1-13), Problem details/counts, Auth directory and managed
security remain named gates, not fabricated from mocks. Gate2 needs independent cross-tool/human review and
exact-head CI. No merge/staging/archive/deployment/activation is authorized; GOV-01 is no waiver. Publish a
partial checkpoint with blocked boxes untouched if approvals/resources remain unavailable.

## Executable probes and safe task accounting

Only after host release/appropriate child authorization:

```sh
GOTOOLCHAIN=go1.25.8 make test-notification-unit SLICE=moderation
# After your owned packages exist:
(cd services/notification && GOTOOLCHAIN=go1.25.8 go test -race ./internal/application/usecase/moderation/... ./internal/application/usecase/digest/...)
(cd services/notification && GOTOOLCHAIN=go1.25.8 go test -race ./internal/adapter/inbound/kafka/...)
GOTOOLCHAIN=go1.25.8 make test-notification-contracts
GOTOOLCHAIN=go1.25.8 make test-quick
GOTOOLCHAIN=go1.25.8 make test
openspec validate add-moderation-notifications --strict --no-interactive
```

Feature SQL after separately reviewed registration/window only:
`NOTIFICATION_FIXTURE_ALLOW=1 NOTIFICATION_RESOURCE_AUTH_REF=<actual-reference> GOTOOLCHAIN=go1.25.8 make test-notification-db SLICE=moderation`.
No make up, Docker/managed/remote DSN, new dependency installation or generator run to bypass a gate.

Commit each coherent task source with change ID+B ID; attach exact tests/errors/skips/results in owned evidence.
After all criteria actually pass, use existing record-task.py against the committed tested ancestor, then commit
checkbox+exclusive task JSON together. Central alone records gate transitions; you never edit another child.
No repeated approval after a permitted successful task. For a gap: minimal failing case+contract reference+
required owner in own progress, keep box unchecked and continue next independent authorized task. Ordinary
source/test work must never become activation, an invented native contract or a staged-readiness claim.
