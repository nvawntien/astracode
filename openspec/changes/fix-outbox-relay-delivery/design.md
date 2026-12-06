## Context

See [proposal](proposal.md) and [assessment](assessment.md). Accepted ADR-0005 §§3–8 fixes identity, byte preservation,
dual publication and aggregate order; accepted ADR-0007 §2 and §5 requires a shared recoverable relay before more
producers. ADR-0011 requires official Goose v3.30.0 migrations and startup version checks. NFR-R01/A03 motivate
recovery; R02/R04 constrain duplicate effects; O01/S13 constrain diagnostics; D05 governs schema changes.

The base is develop a395294; PR #84 is inspected at 4f1cef3, not integrated. No business-event schema is available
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

Order barriers use `(producer, aggregate_kind, aggregate_key, destination, representation_lane)` across facts,
not merely full event type. Lane is explicitly declared by the producer (e.g. v1/v2), so different fact types in
one aggregate/lane cannot bypass each other. Publication uniqueness is `(event_id, destination, full_type)` for
domain facts, scoped to the owner. A unique event UUID on the owning fact record prevents conflicting local
reuse across different types; all publication rows reference that fact and must match its immutable source,
aggregate, sequence and time. No cross-database global registry is introduced; independent producers generate
globally unique UUIDs as required by ADR-0005. Publisher APIs reject conflicting reuse. Fact identities are globally unique
per ADR-0005. Lane/key rules require M1-06 review before real producers integrate.

### Claims, fencing and ordering

Claim only an eligible head of a stream/lane: no lower sequence with unfinished state (including FAILED) may exist.
Use a short transaction to lock eligible stream rows `FOR UPDATE SKIP LOCKED`, then compare/update claim token,
lease generation and expiry before committing. Claiming an arbitrary batch of message rows without a stream-head
barrier is rejected: SKIP LOCKED alone permits later rows to overtake locked earlier rows.

One publication is in flight per stream/lane; independent lanes/aggregates progress fairly in bounded batches.
Completion, retry scheduling, renewal and recovery updates require the current token/generation and affected-row
check, including lease expiry > database now even before takeover; expired owners cannot renew or complete.
Stale owners cannot advance the stream or acquire successor work. Broker I/O never holds the business or
claim transaction open. Default lease 120s, renew at 30s, delivery deadline 30s; refuse unsafe timing combinations.
Stop new sends on cancellation/ownership loss. The bounded sender must not leak unbounded goroutines when a
transport is unhealthy; construct the Sarama client with compatible timeouts and bound shutdown.

A database fence cannot retract a broker send already in flight. A stale holder can produce a late duplicate of
the current publication; it cannot mark progress or send a successor without fresh ownership. Successor eligibility
requires a durable acknowledgement transition for its predecessor, ensuring ordered first-progress; late duplicate
arrivals can be out of order as ADR-0005 explicitly allows. Tests must distinguish these from bypassing an
unresolved predecessor. No total order across aggregates/topics or Kafka exactly-once guarantee is claimed.

### Retry and acknowledgement state machine

States: PENDING → CLAIMED → PUBLISHED on acknowledged durable completion; retryable failure → RETRY_WAIT with a
persisted `next_attempt_at`; deterministic permanent failure → FAILED. Expired CLAIMED is reclaimed with a new
token; PUBLISHED is terminal for normal delivery. FAILED blocks only its ordering lane and remains inspectable.
Defaults: initial delay 2s, exponential cap 60s, bounded jitter [0.8, 1.2] applied before the 60s cap; poll 2s, batch
100. Record send attempts only for an actual send, never for idle/blocked polling. Check eligibility against the
owning database clock; policy scheduling is testable with fake time.

Transient broker/network/database unavailability does **not** exhaust after a poll count: retry with capped
backoff until recovery/cancellation or an explicit operator disposition. Alert when outstanding work exceeds 300s;
this is missed-completeness evidence, not proof NFR-A03 is met. Invalid immutable metadata or other deterministically
permanent local defects enter FAILED immediately with a bounded reason. Unclassified transport errors are treated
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
reset, payload editing, skip barrier or automatic replay of PUBLISHED records. A permanent poison record requires
repair of the producing defect and reviewed recovery; arbitrary deletion/skip is outside scope. Retention of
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
3. Add the next unused Submission Goose SQL migration (currently 00002) and update only Submission's expected
   schema version (currently 1 → 2), preserving other owners' concurrent version updates. Keep released 00001 intact.
4. During a separately authorized cutover, quiesce all old Submission writers/relays, not only the polling loop.
   Backfill each legacy row exactly once: stable publication identity `submission-legacy-<row-id>`, original row
   reference, topic and decimal Submission key, durable-read JSONB textual bytes, sequence ranked by old row ID per
   legacy aggregate. PUBLISHED stays PUBLISHED; unexhausted PENDING becomes PENDING; retry_count >=5 becomes visible
   FAILED with `legacy_exhausted` only when its old state was PENDING, requiring explicit audited recovery.
   Existing FAILED remains FAILED; PUBLISHED never changes back because of a historical retry count. Initialize
   each stream counter to its highest backfilled fact sequence before any new writer can allocate a sequence. Preserve counts/reasons privately; diagnostics
   expose only allowlisted categories. Report malformed/unknown legacy state as a migration blocker, never delete it.
5. JSONB has already normalized historical JSON; backfill cannot reconstruct pre-storage whitespace. Freeze exactly
   the representation read from the old database. New publications persist raw bytea. Do not pretend this rewrites
   M0-14's raw-byte guarantee: retries send their durable bytes unchanged and the correlation value is retained.
6. Validate row counts, published counts, identity uniqueness, payload/Attempt/key equivalence and rollback/fresh/upgraded
   schema fixtures. New writer uses the original Submission transaction to enqueue only in the new store. Old
   outbox becomes read-only evidence; no shadow dual relay and no live copy with old writers racing the backfill.
7. Activate only the compatible application after schema check. Old version-1 binaries refuse startup against 2;
   rolling mixed-writer compatibility is not supported. Rollback after new writes requires a compatible forward
   application or separately reviewed data-preserving reverse translation and quiescence; do not run down/drop
   migrations or restore an old binary blindly. Existing HTTP behavior remains unchanged.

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
