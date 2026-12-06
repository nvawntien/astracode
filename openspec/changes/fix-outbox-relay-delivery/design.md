## Context

See [proposal](proposal.md) and [assessment](assessment.md). Accepted ADR-0005 §§3–8 fixes identity, byte preservation,
dual publication and aggregate order; accepted ADR-0007 §2 and §5 requires a shared recoverable relay before more
producers. ADR-0011 requires official Goose v3.30.0 migrations and startup version checks. NFR-R01/A03 motivate
recovery; R02/R04 constrain duplicate effects; O01/S13 constrain diagnostics; D05 governs schema changes.

The base is develop a395294; PR #84 is inspected at 491862d, not integrated. No business-event schema is available
on this base. M1-06 owns those contracts. Its envelope correlation format and finished-event semantics require
reconciliation with the accepted ADRs. Current tool default reports Go 1.27 experimental; implementation must use
Go 1.25.8 (verified available via `GOTOOLCHAIN=go1.25.8 go version`) and establish Wire v0.7.0 before generation. No protobuf generation is needed.

## Goals / Non-Goals

**Goals:** own-service transactional publication, fair independent-stream progress, visible recoverability and
reusable ports/adapters; preserve the Submission and M0-14 contracts while making failure modes testable.

**Non-goals:** exactly-once broker delivery; Notification's external email effect; live resource operations;
changing judge messages, AttemptID logic, sandbox limits or auth; real domain producers/schemas; general DLT replay.

## Decisions

### Shared core and owning-database adapter

Create `pkg/outbox` for immutable publication values, policy, clock/jitter/sender/store ports and the delivery loop;
`pkg/outbox/postgres` implements the common SQL persistence semantics in the caller's own database. `pkg` already
uses GORM/PostgreSQL and Sarama, so no new persistence framework is needed. A small Sarama sender publishes stored
bytes and key only; optional observation hooks have no dependency on service internals or correlation parsers.
A clock and jitter source make tests deterministic. The core imports no Submission internal package.

Submission's application port remains the transactional enqueue boundary. Its persistence adapter obtains the
existing transaction from `txCtx` and explicitly passes that owning transaction to shared enqueue; a missing
transaction is an error, not an autonomous commit. Preserve create/rejudge use-case logic. A thin service relay
adapter supplies M0-14's correlation/logging/metrics hooks and readiness while delegating mechanics to the core.
Avoid a service-local copied relay or a shared package importing service internals. Keep domain-event validation
at the producer boundary; the relay is opaque to business payloads. Synthetic domain publications test the reusable
contract; implementing real producers belongs to later changes.

### Publication layout and sequence allocation

Use new owner-local `outbox_facts`, `outbox_publications`, `outbox_streams` and append-only
`outbox_recovery_actions` tables, retaining `outbox_messages` as frozen legacy
migration evidence. This avoids converting the old numeric aggregate field into the UUID/string identity used by
future services, and preserves raw new bytes in `bytea`. A publication has the immutable fields and unique keys in
[contracts/relay.md](contracts/relay.md). Event UUID is optional for legacy judge commands; never substitute an
AttemptID or publication ID for a domain-event identity.

Allocate a monotonic fact sequence under a producer/aggregate stream-row lock **inside the originating state
transaction**; all representations of one fact share that sequence. Allocate all required publication records in
that transaction and validate every representation before commit. A database sequence or created timestamp alone
cannot order concurrent commits: a lower allocated row ID can commit later. A serialized stream counter removes
that race; enqueue to multiple streams uses a deterministic lock order. Rollback leaves no visible publication.

Order barriers use `(producer, aggregate_kind, aggregate_key, destination, representation_lane)` across facts.
Lane is resolved from the immutable reviewed mapping registry described in contracts/relay.md, never an arbitrary
producer request string. Consistent cross-type/version mapping, a unique fact/destination/lane obligation and
serialized mapping evolution prevent accidental bypass. M1-06 owns real type inventory/mappings; shared tests use
synthetic mappings only. Fact UUID has an owner-local unique guard, and all siblings reference its immutable
source/aggregate/sequence/time. Conflicting key, aggregate or lane metadata rejects the entire owning transaction.

### Capacity-aware claims and supervised sends

The 100 value is a candidate scan ceiling, **not** a claim reservation batch. Default execution capacity W=4;
reserve a free execution slot before claiming and claim at most min(free slots, 100) heads. There is no claimed
work queue. A slot stays occupied until its sender is stopped/reaped, including uncertain late completion. A
claimed record whose executor cannot start is released with its current token without counting a send, or expires
without send; it is never renewed indefinitely while waiting. Saturation stops new claims.

Default lease 120s, renewal 30s, send deadline 30s from helper launch (including client initialization), shutdown
budget 5s. Before starting each send, perform a fenced database preflight requiring sufficient remaining lease
for the send plus shutdown margin. Renewal runs only for active work and ends on cancellation/loss/deadline.
A 30s tick is not proof of ownership. All claim mutations take row locks first and then evaluate fresh database
`clock_timestamp()` against expiry; transaction-start `now()` or a pre-lock application timestamp is unsafe after
contention. Apply bounded lock/statement timeouts, reject expired owners even without takeover and check row counts.
Business/claim transactions never span broker I/O. A successful preflight cannot prevent later lease loss; broker
side effects are uncertain and late duplicates remain possible, but stale database advancement is forbidden.

Inspected Sarama v1.46.2 sync_producer.go: SendMessage unconditionally writes producer.Input and waits on expectation;
Close calls AsyncClose and waits on a WaitGroup. Neither has context cancellation. Socket timeouts and goroutine
wrappers cannot guarantee a total send/close deadline. Use the existing SyncProducer inside **at most W supervised
sender helper processes**, one unresolved message per child and bounded IPC, not per-request detached goroutines.
The helper is a new Submission-owned binary, not a modification to M0-14's main/correlation implementation. Parent
retains diagnostics and DB authority; child gets only trusted producer configuration and the immutable message,
never database authority: whitelist its environment and inherited descriptors instead of inheriting application
DB credentials/connections. Use owned process groups and Linux parent-death termination so a crashed relay cannot
leave helpers running across restarts; verify/reap surviving owned helpers before new capacity is admitted.
Unsupported supervision fails startup rather than falling back to detached goroutines. Bound frames to supported persisted-message sizes without imposing the domain 64KiB cap
on legacy judging. Do not log IPC contents or pass credentials through command arguments.

Parent deadlines select on bounded IPC and process completion. On timeout, cancellation or lost ownership, stop
admission, terminate/kill the owned child and reap it before reusing that slot. No replacement child while its
predecessor is unreaped; if reaping cannot complete within the shutdown budget, enter terminal unhealthy state,
stop all claims and require process-supervisor recovery rather than accumulating workers. Normal helpers close
Sarama; a hung Close is terminated by the same process boundary. Configure finite Sarama network/metadata/retry
limits as additional safeguards, not the cancellation guarantee. Shutdown stops claims, cancels bounded DB work,
terminates/reaps up to W helpers and reports unresolved obligations for lease recovery. OS process supervision and
helper packaging must be proven in isolated tests and independently budgeted; no managed rollout is authorized.

A child killed after broker acceptance can leave an unknown acknowledgement. Even an acknowledged IPC reply needs
a successful unexpired fenced status write. Retry identical bytes after recovery; late duplicate broker arrivals
are allowed. Never release execution capacity solely because the caller's deadline elapsed while a sender survives.
An unresolved predecessor blocks its lane; unrelated lanes can use remaining capacity. No database fence can undo
an in-flight broker send or promise exactly-once publication.

### Retry and acknowledgement state machine

States: PENDING → CLAIMED → PUBLISHED on acknowledged durable completion; retryable failure → RETRY_WAIT with a
persisted `next_attempt_at`; deterministic permanent failure → FAILED. Expired CLAIMED is reclaimed with a new
token; PUBLISHED is terminal for normal delivery. FAILED blocks only its ordering lane and remains inspectable.
Defaults: initial delay 2s, exponential cap 60s, bounded jitter [0.8, 1.2] applied before the 60s cap; poll 2s, candidate scan ceiling
100 (claims remain limited by reserved free slots). Keep durable dispatch reservations distinct from actual sender-invocation observations, failed sends and uncertain
outcomes (contracts/observability.md); idle/blocked polling increments none. Check eligibility against the
owning database clock; policy scheduling is testable with fake time.

Transient broker/network/database unavailability does **not** exhaust after a poll count: retry with capped
backoff until recovery/cancellation or an explicit operator disposition. Alert when outstanding work exceeds 300s;
this is publication-delay evidence only, not proof NFR-A03 was met or missed. Invalid new publication data is rejected before the owning state commits. A corrupt/irreparable persisted
obligation enters FAILED with a non-requeueable quarantine disposition; requeue cannot fix immutable bytes. Unclassified transport errors are treated
as retryable/uncertain, not evidence the broker had no effect. Old numeric retry counters are retained for history.

Broker acknowledgement is insufficient to mark PUBLISHED in memory; the fenced database transition must commit.
If that write fails, lease recovery resends the identical publication. Do not rebuild the envelope or reserialize
legacy JSON for diagnostics. M0-14's `PayloadContext`/`PayloadAttemptID` run in the service hook and cannot rewrite
stored bytes or business validation. The consumer owns durable effect idempotency; the relay does not deduplicate
judge jobs by event UUID or invent domain envelopes on the legacy path.

### Failure visibility and recovery

Preserve M0-14's private metrics listener, correlation helpers, Ready signal, sanitized lifecycle events and existing
metrics names/labels. Add lifecycle measurements through the hook contract after integration, with fresh owner-local
snapshots and bounded labels. New `FAILED` must not disappear merely because M0-14's old SQL counts only PENDING.
The compatibility projection and new gauges/alerts are specified in [contracts/observability.md](contracts/observability.md).
No payload, source, user IDs or arbitrary error strings are diagnostic labels or logs.

Provide an owning-service CLI for inspect (metadata only) and explicit-ID requeue of FAILED records. Require the
existing authorized local management path/database authority; no public recovery endpoint. Compare expected state
and generation, refuse claimed/published work, retain audit entries and identity/bytes/sequence. No bulk destructive
reset, payload editing, skip barrier or automatic replay of PUBLISHED records. Retryable dependency/configuration problems require repairing the dependency/configuration, not payloads.
Persisted corrupt bytes require a separately reviewed remediation change and Orchestrator/owner policy approval;
this CLI refuses them. Keep the lane blocked and the original evidence visible. No repair/skip/delete capability
is introduced by M1-13. Retention of
published records/dedup evidence is unchanged; general replay/DLT tooling remains M4-05. Replay invariants are
verified through a synthetic harness without shipping a new replay product.

Supply narrowly scoped alert rule assets and rule-test fixtures with the shared package; have deployment/observability
owners review wiring into their private evaluator in a separately authorized runtime acceptance environment.
No production configuration changes or Azure operations are in this change. Rule evaluation,
visibility through the authorized operator path and approved loading are explicit readiness evidence, not inferred
from having a YAML asset. Full SLO dashboards/paging strategy remain M3-05.

## Risks / Trade-offs

- Stream locks serialize a hot aggregate → bounded transactions; independent streams progress. Test concurrent
  enqueue/rollback, not just fake-store happy paths.
- Lease takeover can redeliver → fences protect durable progress; consumers retain current-attempt/event effects.
- Permanent head blocks its lane → expose failed/blocked counts and recovery; do not silently violate order.
- New layout adds migration/cutover work → additive tables, immutable source retention, exact backfill reconciliation;
  no mixed old/new writers/relays. No new database/server/shared resource is needed for the runtime design.
- M0-14 touches the integration seam and could change before merge → pin, re-diff and obtain owner review; tasks
  distinguish pre-integration isolated core from deferred service/telemetry integration. Never cherry-pick native fixtures.
- Monitoring does not exist on this base → core hooks can be tested offline, but runtime observation/alert claims
  wait for M0-14 and a separately approved isolated acceptance environment.

## Migration Plan

1. After Gate 1 and separate apply authorization, build isolated core/store and tests first. Do not change the
   existing service relay/diagnostics before the M0-14 integration gate. Never deploy from this proposal.
2. After PR #84 merges, merge/rebase its reviewed develop normally, refresh the exact overlap inventory and resolve
   seams with its owners. Preserve its tests/helpers; generated files follow source after verified toolchain setup.
3. Add versioned **additive** owner-local tables, cutover-state/epoch records, legacy DML guard trigger and
   resumable backfill/checkpoint support in the next unused Goose migration. Preserve released SQL and legacy
   columns/bytes. This is schema compatibility under NFR-D05 and retained ADR-0006; deliberately breaking reader/
   writer activation is a separate coordinated application gate, not a claim of rolling compatibility. ADR-0011
   remains the official Goose CLI/startup policy; do not resurrect its superseded custom managed runner.
4. Before freezing/backfill, a separately reviewed infrastructure-owner cutover plan must prove all old producers
   and relays stopped, restart admission disabled, and old **broker publishing authority revoked or equivalently
   isolated** (e.g. controlled credential/network/process boundary). A DB trigger cannot prevent a cached legacy
   relay publishing. If old/new publishing authority cannot be separated and verified, cutover is BLOCKED. M1-13
   does not implement or authorize managed ACL/network/deployment changes; this is an external activation prerequisite.
5. Install/verify the durable LEGACY → FROZEN boundary transactionally under an exclusive legacy-table lock:
   drain pre-existing writes, bound lock wait with timeout and abort rather than freeze around surviving old
   transactions. The guard rejects every subsequent legacy insert/update/delete, including already-running old
   writers/relays; startup schema checks additionally reject old restarts but are not the fence. New enqueue/relay
   activation requires ACTIVE epoch, not merely schema version 2. Record artifact/epoch, source row bounds/counts
   and verified old-publisher exclusion. No backfill begins before both DB and broker fences are evidenced.
6. Backfill frozen legacy rows in bounded keyset batches (default <=1000, short transactions, lock/statement budgets;
   tune only after size rehearsal). Each batch atomically commits exact immutable identity/bytes/state mappings and
   its checkpoint/digest/count evidence. Retry compares existing mappings for exact equality; conflicts block, never
   overwrite or silently skip. LEGACY/FROZEN/BACKFILL/VERIFIED/ACTIVE progress is durable and forward-only. Interruption
   rolls back that batch and resumes from the last verified checkpoint, without a long all-data Goose transaction.
   Legacy publication identity remains submission-legacy-<row-id>; PUBLISHED remains published, old FAILED remains
   failed, and exhausted PENDING becomes visible legacy_exhausted with explicit recoverability classification.
   JSONB historical whitespace is unrecoverable: freeze the exact durable-read representation; new storage uses bytea.
7. Before activation, reconcile every source row, immutable payload/Attempt/key, all states/counts, unique identity,
   batches/digests and per-stream counters. Initialize counters to the backfilled maximum. In one final fenced
   transaction verify completeness/checkpoints and mark ACTIVE. New writes cannot race unfinished backfill. Failed
   verification leaves new service unready, old fences intact and recovery pending, not automatic rollback.
8. An old process surviving/restarting must fail legacy DML **and** its cached broker send; a new process before
   ACTIVE must fail closed. Prove these negative cases using independently authorized fixtures. After new writes,
   only a verified compatible forward application/repair can resume. Never unfreeze old writers, reset version
   history, run destructive down migration or restore version-1 binaries blindly. Reversing cutover or translating
   new records back requires a separately reviewed data-preserving recovery plan, backup/evidence and explicit
   authorization; before activation an interrupted backfill resumes forward with old authority still excluded.

## Verification and doc impact

The [tasks](tasks.md) map every delta scenario to future evidence. Use owner-local disposable PostgreSQL and Kafka
fixtures with unique labels/ports and resource budgets approved before running them; never use M0-14's fixtures,
Azure, native acceptance or shared benchmarks. Unit tests use fake time; integration tests include real transaction
locks and two processes plus a deliberately delayed sender/status-write failure. A fake broker alone cannot prove
Kafka/DB recovery. Record all skipped suites explicitly. Toolchain must be Go 1.25.8; Wire is declared v0.7.0 but its
exact generation command must be verified before running it. Do not add protobuf generation.

Implementation doc impact: update source-grounded docs/codebase/{ARCHITECTURE,FLOWS,DATA,CONCURRENCY,TECH_DEBT,DEVELOPMENT}.md
and add the operator recovery guide with links to the reusable internal contract. M1-06 retains its contract index
and event inventory; do not overwrite or edit its member artifacts. Never edit accepted
ADRs, other members' schemas/proposals, delivery plan or main specs directly. Main specs change only via eventual
approved archive. Planning changes only this change folder.

## Open Questions

Deferrable details: final test helper names, tuning within the validated timing bounds, and the final private
alert receiver/installation identity in a separately authorized environment. These do not change delivery semantics.
Gate 1 must review the new layout, lease/ordering contract, explicit old-reader cutover, alert loading prerequisite
and M0-14 waiting boundary; unresolved approval is a gate, not assumed consent.

## Authorized bounded continuation

Gate 1 was approved at 3df0fbf4fc809284aaa8418d450339b0fce67c05; current implementation status is in progress.md.
M1-13-I01…04 refine the isolated tasks only: independent one-claim workers without a global batch sleep, enforced
current-generation dispatch/outcome transitions, atomic expired-dispatch uncertainty, and signal-before-reap
child identity ownership. Exact rules are in contracts/relay.md and review-continuation.md. Shared fixture schema
adds outcome_generation; it is not a production migration. Tasks 2.1–3.3 still require reviewed M0-14 integration
and separate apply authorization. Phase C execution is held for timing coordination at the user's instruction.

Product workload PR #91 is a separate unmerged draft, not an accepted replacement NFR here. Its proposed 0.5/s
sustained contest peak removes the previous numerical assertion that a theoretical 2-publication/s scheduler is
already below submission demand. Publication multiplicity, short bursts and recovery are separate. Avoidable
batch barriers/poll sleeps are corrected without claiming throughput or dropping reliability/ownership bounds.
Per-publication supervised processes remain the candidate; review-continuation.md evaluates costs and simpler
alternatives without replacing it or prescribing production resource settings. Actual Kafka evidence is pending.
