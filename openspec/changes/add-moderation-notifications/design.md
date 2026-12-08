## Context

See [proposal.md](proposal.md), [NC-03/04](specs/notification/spec.md) and assignment [Issue97](https://github.com/nvawntien/astracode/issues/97).
Read [shared design](../../../docs/architecture/notification/design.md),
[persistence/ports](../../../docs/architecture/notification/persistence.md),
[event integration](../../../docs/architecture/contracts/notification/README.md#event-integration),
[accepted registry](../../../docs/architecture/contracts/events/registry.json), Accepted ADR0005/0007/0011 and
Accepted ADR0015. NFR-R04/privacy/recovery obligations in the proposal apply; tasks.md owns verification.
Foundation decoding/transaction/native ports exist at the approved local baseline, not live Problem/Auth servers.

## Goals / Non-Goals

Deliver safe author history and daily authoritative count-only digest. No detail/comment storage, Notification
moderation-detail RPC, cross-service SQL, producer/server implementation, SMTP, Contest or business activation.
B01/B02 need no live directory; unavailable external native sets gate only affected adapters and real acceptance.

## Decisions

### Boundaries and reusable interfaces

Own services/notification/internal/application/usecase/moderation/ and digest/; adapter/inbound/kafka/moderation*.go;
adapter/outbound/persistence/postgres/moderation*.go and digest*.go and matching tests. After native owner review
only, own adapter/outbound/auth/digest_directory*.go and problem/review_counts*.go with their module dependencies. Abbreviated paths are under
services/notification/internal. No shared Actor/entity/port/testkit/base-frontier/transaction/schema, migration,
CI/harness, proto, runtime composition, UI or Auth/Problem server edits. A feature-private digest port can live
beside its usecase, without inventing a shared wire contract or changing frozen signatures.

Kafka adapters decode/select and delegate typed facts. Usecases map/orchestrate; EffectWriter performs only
owning SQL within the provided pgx.Tx and never commits its caller's transaction or does network work. Reuse
base.Decoder, entity.Fact/Effect/Reference/CountsSnapshot/RecipientPage, outbound.EffectUnitOfWork,
postgres.Store/EffectWriter, base.Frontier and testkit.Clock/MemoryTransactions/RPC/EventRecord/EventAssets.
ReviewCountsReader.Snapshot(ctx,requestUUID,dueAt) and DigestRecipientDirectory.ListSnapshot(ctx,requestUUID,
snapshotUUID,dueAt,pageToken) remain frozen shared ports. The digest uses feature-private readers that include the native observation timestamp.

### B01 — safe immutable fact mapping

Consume only astracode.problem.pre-check-completed.v1 and astracode.problem.moderation-decided.v1, source
astracode/problem-service, topic astracode.problem.events, exact subject key, shared content-review cohort.
Reuse accepted JSON schemas directly; do not copy or modify them. The decoder already validates raw bytes,
routing, exact numeric identity and optional compatibility. Payload.user_id is recipient, not a directory.

Failed precheck maps to PrecheckFailed; passed/system_error yields no failure notice. Approved/changes_requested/
rejected decisions map to matching entity.Kind; rejected keeps required controlled reason_category. Retain
content_kind, exact Fact.Subject text, review/decision UUIDs. Problem IDs can exceed2^53; quiz IDs are UUIDs.
No decision_id invented for precheck, no comment/diagnostics/premium text/title/address/URL projection. Output is
a declarative effect plan, not persistence/send. Distinct decisions remain separate historical notices; no
arrival-time current-winner replacement. Fact identity is source+id, not broker/publication identity.

### B02 — atomic fact/effect/version/disposition and offsets

Observe broker records through the shared claim-generation Frontier. Apply accepted plans, including no-effect
passed/system_error, through ApplyFactOnce with completed disposition. Unsupported/unselected/malformed/routing
mismatch uses existing sanitized disposition path without business dedup. Mark durable only after successful
commit; acknowledge only the contiguous durable observed prefix. DB failure leaves unresolved work; old rebalance
generation cannot acknowledge, and feature code never calls MarkMessage for a later completed record. Serial
processing per partition is the baseline; do not invent another concurrent offset protocol.

Foundation Store inserts fact/effect receipts, orders recipient locks and supplies the same transaction to the
feature moderation EffectWriter. Writer validates in_app/kind, inserts matching inbox target/origin/reference,
then increments recipient version in that transaction. Bind validated Fact context immutably per call if needed;
never shared mutable lastFact or a second transaction/commit. This is independent of Inbox's unmerged reader.
Schema2's deferred exact-target constraints remain active. Known identical duplicates recover existing effects.
The approved conflict policy preserves the existing fact and effects, records a durable sanitized incident, and
holds the unresolved Kafka position. Decoder recovery requires separately authorized owning maintenance identity
and exact original evidence. The current adapter preserves the unresolved partition hold. Durable incident and
controlled recovery wiring await the central persistence decision.
[Exact event-owner decision](https://github.com/nvawntien/astracode/pull/104#issuecomment-7512524123).

### B03 — due window, session lock and run fencing

Use injected clock to calculate local date,09:00 due and exclusive09:15 cutoff in Asia/Ho_Chi_Minh, including
UTC/local boundaries. No historical daily backlog. A dedicated PostgreSQL session holds the nonblocking
advisory lock for digest-kind/date throughout a run; do not return a session-locked connection to the pool.
Lock loss cancels outstanding RPC/admission and prevents writes; reacquisition needs reviewed persisted fencing.
Use feature-private lock/storage doubles for permitted local logic; never enable the production scheduler.

Time before due yields no work; source/lock unavailable is deferral within the window, never authoritative zero.
No new effect attempt starts at or after cutoff. The owning transaction checks admission after any blocking
locks. It cancels work at cutoff and reconciles unknown outcomes on the primary. The run retains effects
that were admitted before cutoff and later committed. Candidate persistence remains gated on central
promotion and focused Apply authorization.

### B04 — reviewed count/directory clients

ADR0015 and the exact Auth directory-r2 and Problem/Quiz digest-counts-r2 contracts have owning approval.
Local adapters use the approved generated clients from `a6f50dc24622d594d88d6e888241de7d50aa265f`.
Auth/M1-07/M1-08 own the servers and their conformance evidence.
[Native handoff](https://github.com/nvawntien/astracode/pull/100#issuecomment-7512203385)
· [B04 Apply expansion](https://github.com/nvawntien/astracode/pull/100#issuecomment-7512523534).

Native UUID, int64 and Timestamp use certificate-verified private transport and method-scoped Notification
identity. The caller reserves every RPC before I/O and caps each call at two seconds, each operation at
three calls in five seconds, and each operation across run recovery at nine calls. Stable request/snapshot/page
bindings recover lost replies until expiry or budget exhaustion. Auth returns ordered, unique active
nonsuspended Moderator/Admin UUIDs. Counts cover both nondeleted Pending and claimed-undecided Problem/Quiz
items. Unavailable or incomplete evidence leaves the batch open. No RPC runs inside an effect transaction.

### B05 — frozen evidence and restartable count-only fanout

Persist/recover first successful Problem count snapshot with exact browser-safe counts. Both0 closes the date
without effects. Nonzero requires frozen successful count evidence and COMPLETE same-generation Auth recipient
snapshot before fanout. Partial directory is not complete, outage not0, expired snapshot not a new population.
Durable request/expiry/run identity depends on the central mapping above; internal doubles prove logic only.

For each frozen recipient, use one owning transaction: validate daily/run/lock/cutoff evidence; lock recipient
state in the reviewed order; insert unique daily recipient, matching inbox origin/target/count/date; increment
recipient version once and commit recipient status together. No fabricated Kafka event/effect receipt for local
digest jobs, no network in this transaction. Preserve schema2 digest target FK and recover stable inbox IDs.
Dedup/uniqueness remain necessary despite advisory locking.

Lost COMMIT reply stays unresolved until the primary serializes with the in-flight transaction. After cutoff,
recover existing effects and retain every actual pre-cutoff-admitted commit, even if first observed after cutoff.

### Candidate BatchStore mapping

- Bind the live lease to `DigestSession`. Map contention from `AcquireDigestSession` to a no-owner result,
  `Load` to the two `LoadEvidence` reads, and `ResolveInRun` to the session resolver. After release, use
  `ResolveDigestRecipient` with its recovery lock. Busy or unavailable recovery means unresolved.
- Map `PrepareRequest` and `ReserveCall` directly with the stable source/page binding. Treat uncertain
  preparation or reservation as no permission to send. Native evidence retains `observed_at` separately
  from the frozen shared DTOs. Central and feature UUID derivations match.
- Central owns generation, uniqueness, and the version increment. The feature writer inserts the typed
  inbox row from the helper's date, recipient, target and counts. Successful `CommitRecipient` provides
  `TargetID` and `Exists` with an empty `ObservedAt`. The two resolvers provide the primary observation,
  including when absence is proved. No caller assigns a commit timestamp.
- `FreezeEvidence` and `LoadEvidence` need a precision decision before adoption. Native Timestamp supports
  nanoseconds, while the candidate's PostgreSQL `observed_at timestamptz` round trip retains microseconds.
  `FreezeEvidence` compares exact timestamps, so a valid sub-microsecond replay can conflict with the
  original write. This checkpoint preserves full native precision in clients and doubles.

## Risks / Trade-offs

Owning server conformance, private listener identity/ACL, and capacity remain required for acceptance. The
candidate received central SQL verification and awaits promotion. Feature SQL and Kafka evidence still require
registered selectors and a separately approved resource window.

## Migration Plan and lifecycle

No runtime migration is performed by this proposal. Reuse frozen Notification Goose00001/00002 and expected
schema2; any later additive SQL version is centrally allocated/reviewed, never runtime DDL, cross-service SQL
or a member-renumbered migration. Keep composition/routes/workers disabled; central integration owns eventual
wiring. Rollback disables feature code without deleting receipts/history or automatically running Goose Down.

Follow [Team Workflow](../../../docs/process/workflow.md): assignment in the linked GitHub Issue; Gate1 on the
actual child draft PR with proposal/contract scope; same child PR for Apply and independent cross-tool/human
Gate2. Technical guidance lives here, task definitions/verification in tasks.md, session progress/blockers in
progress.md. The previously approved central ledger/task-receipt checks remain existing evidence mechanisms,
not substitutes for issue assignment, PR review or permission. Do not add another packet/bootstrap/approval
framework, copy personal prompts into architecture docs or maintain a second child progress record.

Normal branching is feature/<change-id> from develop with one accountable owner. The Orchestrator-approved
**DEV-READY exception** allows only limited isolated local work from
ba3a36e152b8cfcfe0026142f94ea280f544c0fb (implementation ancestor b058120a8845833122b91b5f9778e4873cd7ba8a),
before Foundation merge/archive/F-READY. The Orchestrator accepted independent technical Gate1 review of the
proposal at `82fbd5d6cfe145b08bda97242300cbc3e636bbd0` and authorized bounded DEV-READY Apply. The approved review-boundary exception
reviews the child proposal delta against the immutable DEV-READY base while disclosing inherited Foundation
changes in the develop-targeting draft PR. Do not copy a
current whole ledger or R10 runtime into a child to manufacture readiness. F-READY remains unpublished.

No per-task approval is needed for ordinary continuation inside an actually approved scope. At a blocked
criterion, leave the task unchecked, update the single child progress.md, and continue another authorized
independent task. Actual native-owner/resource gates remain selective. No merge, staging, archive, deployment,
activation, Azure or bypass is authorized. GOV-01 is the previously approved M1-10 timing policy, not a staging
or archive waiver; Foundation's own lifecycle and later F-READY publication remain genuine separate gates.

Doc impact: update this child's existing proposal/design/tasks/progress and owned feature documentation as
implementation occurs. Final Integration owns shared router/gateway/frontend-shell and final API publication;
accepted ADRs/event contracts, product/delivery plan, workflow and canonical specs are not rewritten here.
