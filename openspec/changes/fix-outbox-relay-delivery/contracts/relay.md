# Draft internal publication contract

Production integration draft; the authorized isolated shared core exists under pkg/outbox, without service integration. **NON-BREAKING** legacy judge wire; **BREAKING internal**
store/relay interface replacement, coordinated owning-schema/reader cutover. No HTTP, gRPC, protobuf or business
Kafka contract change. M0-14's optional diagnostic extension remains owned by its author.

## Immutable publication inputs

| Field/concept | Rule |
|---|---|
| publication_id | Nonempty stable owner-local string; unique primary identity for one representation/destination; legacy backfill `submission-legacy-<id>`; new enqueue allocates UUID string |
| event_id/source | Required globally unique fact UUID plus stable source for domain facts; absent for legacy judge messages. Distinct facts never reuse ID |
| aggregate stream | Producer + aggregate kind + nonempty aggregate key; all user-facing meaning remains owned by producer |
| sequence | Positive monotonic fact order allocated under stream lock in the same state transaction, shared by sibling representations |
| destination / key | Valid configured topic plus exact UTF-8 key bytes; legacy decimal Submission ID, domain key = subject |
| full_type / representation_lane | Domain type selects M1-06 payload schema. Lane resolves from a stable reviewed registry across fact types/versions; caller overrides are rejected. Legacy uses declared judge-job lane without claiming CloudEvents |
| payload_bytes | Immutable byte array; no relay reserialization; new domain value <=65,536 encoded bytes, legacy judge size limits unchanged |
| created time / correlation | Domain time/correlation are already persisted in envelope. Relay diagnostic hook reads known fields without changing bytes. Never synthesize request correlation from publication/event identity |

An owning fact record uniquely guards each local domain event UUID and its immutable fact metadata; publications
reference that record. Recovery actions have unique action identities and append-only audit entries.
Unique publication obligation per fact/destination/full_type; multiple obligations for one event cannot collapse to
one delivery record. All-required enqueue API validates all records then writes them on the supplied owning state
transaction; no partial commit. Future producers own full envelope/data/topic/key validation under M1-06. Synthetic
fixtures here exercise the contract only and are not event-schema definitions.

## Store operations (conceptual signatures)

- `EnqueueAll(ctx, owningTx, fact, publications)` allocates stream sequence under lock and inserts every obligation.
  No implicit transaction fallback. Atomic rollback covers business state and publication writes.
- `ClaimHeads(ctx, reservedSlots, owner, lease)` returns independently eligible heads with opaque tokens/generations;
  ordering barriers include failed, leased and retry-wait heads. Fair bounded selection across lanes.
- `Renew(ctx, id, token, generation)` only for current ownership; database expiry/time authority, affected-row check.
- `Complete(ctx, id, token, generation, brokerAck)` records PUBLISHED only after acknowledgement and durable update.
- `Retry(ctx, id, token, generation, reasonCategory, dueTime)` persists retry eligibility; no idle-poll increment.
- `Fail(ctx, id, token, generation, reasonCategory)` retains immutable work as FAILED and preserves barrier.
- `Inspect(ctx, ids)` returns metadata only through authorized owner management; no payload/source/user identifiers.
- `RequeueFailed(ctx, ids, expectedGeneration)` refuses claimed/published records, audits transition, preserves content.

Every claim mutation requires matching token/generation and an unexpired lease under database time, even before
another owner reclaims it.

Only shared store adapter uses these database operations; domain/business rules remain in producer application.
Sarama sender consumes stored topic/key/value with bounded deadline. DB claim tokens fence state progress, not
broker side effects; late duplicates remain allowed. ACK/status failure never reports exactly-once publication.

Mutable delivery fields: state, generation/token, owner, lease expiry, distinct dispatch/failed/uncertain counters and immutable legacy baseline, failure disposition, next due time, ack coordinates,
sanitized failure category, transition/audit times. Uniqueness and affected-row checks are enforced transactionally.
The design specifies lifecycle defaults and migration; SQL and Go names can vary without changing these rules.

## Recovery and compatibility cases

| Case | Required result |
|---|---|
| Same fact, v1 ACK/v2 fail | Same event UUID, distinct publication IDs/status; retry only missing obligation |
| Retry/restart/ACK-write split | Identical bytes/key/type/time/correlation and publication identity; possible duplicate delivery |
| Legacy wrong-type diagnostic property | Reuse M0-14's parser; do not reject/rewrite business bytes or replace AttemptID |
| Expired token late completion | No state update/stream advance; current owner recovers same obligation |
| Replay fixture | Original evidence retained; consumer effects remain deduplicated across version switch; unsupported sibling does not poison history |
| Permanent failed head | Block that lane; others progress; explicit-ID requeue only for validated recoverable work; corrupt data requires separate remediation |

No runtime replay of published records, new public admin route or DLT replay product is introduced.

## Reviewed lane registry and integrity — M1-13-01

Use a versioned, owner-reviewed mapping registry keyed by producer, aggregate kind and full fact type; it resolves
canonical aggregate identity/key extraction, destination and representation lane. Producers supply typed facts,
not arbitrary lane strings. Store the mapping version and resolved metadata immutably. Different fact types in the
same ordering cohort use the same lane; version siblings split only as explicitly reviewed with M1-06. Validate
requested aggregate/source/subject/key/destination/lane against that registry before any state transaction commits.
Unknown mapping, inconsistent aggregate kind/key, conflicting metadata or an undeclared lane is rejected. Stable
aggregate identity cannot be changed to bypass an older failed head.

Enforce uniqueness `(fact_id, destination, lane)` as well as publication identity and fact/destination/full_type:
at most one publication occupies a fact sequence in one destination/lane. Multiple same-fact outputs to that lane
are rejected atomically, not arbitrarily ordered by row ID. A reviewed mapping needing multiple outputs must group
them in one contracted representation or obtain a separately reviewed deterministic sub-order extension first.
Concurrent enqueue uses the same registry version and database constraints/stream locks, not just process checks.

Mapping evolution is reviewed contract migration: no per-request, per-fact-type or deployment-instance lane suffixes.
Reject mixed incompatible mapping versions for one active aggregate. Quiesce the affected producer, drain/resolve
old lanes and carry forward the aggregate sequence under a fenced mapping-version transition before a new mapping
becomes active. A failed old head cannot be escaped by declaring a new lane. No automatic rebucketing of existing
records. M1-06 retains real event type inventory and approves its mapping handoff; synthetic examples here are not
new schemas. Any non-draining lane migration needs separate reviewed barriers and evidence before authorization.

## Execution capacity and claim timing — M1-13-02

ClaimHeads takes a reserved free-slot count, not an arbitrary limit of 100. Cap W=4 active child senders; 100 caps
candidate scanning only. No claimed backlog is held behind busy senders. Queued-but-not-started records require a
new database preflight and enough lease for 30s send +5s termination; otherwise release without send or expire.
A DB lock must be acquired before sampling clock_timestamp and checking current token/generation/expiry. Use fresh
clock again at the transition; statement/lock timeouts bound contention. Never trust transaction-start time or
client-supplied now as expiry authority. Cancellation or lost claim prevents any new send/renewal.

The supervised helper-process lifecycle in design.md is normative: SyncProducer.SendMessage and Close have no
context deadline. Caller timeout does not stop them. Hold the bounded slot until child reaping; kill/reap hung
children, stop all claims if cleanup fails and never spawn unbounded replacement workers. IPC acceptance is not
broker acknowledgement; killed/late replies are uncertain and require identical redelivery under the state fence.
No DB/business transaction is kept open while publishing. Helper startup and Sarama initialization count within
the same 30s send budget. Existing Sarama dependency and legacy wire settings remain the basis; no new broker
protocol or correlation decoder is introduced.

## Failure classification and remediation — M1-13-04

- Dependency outages and repairable producer configuration/credential/topic availability problems use scheduled
  retries with bounded per-attempt work, backoff and alerts. An operator can repair configuration without editing
  immutable obligations; neither polling nor missing acknowledgement proves permanent data failure.
- Invalid new bytes or aggregate/key/lane/schema/size metadata reject the entire owning transaction before commit.
- Corrupt, malformed or irreparable persisted obligations enter visible FAILED/quarantine with a sanitized reason
  and non-requeueable disposition. Legacy exhaustion is requeueable only if immutable validation succeeds and the
  underlying dependency/configuration issue is resolved. Unknown classification fails closed to inspection/review.

Requeue revalidates disposition and immutable data against the frozen mapping; it repairs no bytes. It refuses
quarantined corrupt data even after producer code is fixed. Keep original evidence, audit, failed/blocked gauges
and ordering barrier. Replacing/amending a corrupt obligation, compensating a business effect or releasing its
barrier requires a **separate remediation proposal**, owning-service/consumer impact review, product policy where
needed and explicit Orchestrator approval. M1-13 provides inspection and refusal, not destructive deletion,
arbitrary payload editing, automatic skip, new fact fabrication or general DLT replay.

## Revised dispatch and lifecycle enforcement — M1-13-I01…04

Run uses at most W independent workers, one capacity reservation and at most one claim per worker. A successful
worker immediately checks eligible backlog; only an idle or dependency-error path waits for Poll. Finite Once
is a test/adapter operation, not the continuous scheduler. A slow slot cannot impose a batch barrier on others.
Capacity remains held through sender cleanup; one runner owns a process sender and concurrent Run is rejected.

Preflight durably reserves dispatch_generation=current generation once. Complete requires that current unresolved
reservation, a live token/generation and partition/offset >=0 (zero is valid); it records outcome_generation with
PUBLISHED atomically. Retryable/Uncertain require an unresolved reserved generation and atomically record its
outcome/counter once. These are trusted owning-adapter observations, not SQL proof of a Kafka acknowledgement.
Deferred is only for undispatched claims; Release and pre-send quarantine likewise reject current reservations.
After preflight, a no-start/capacity/deferred sender report is conservatively uncertain; no release erases evidence.

Takeover of an expired CLAIMED generation increments uncertain_count only if dispatch_generation equals the old
generation and outcome_generation does not. Recording that outcome and granting the new token/generation happen
in one database transaction under the same row lock. Rollback rolls both back. New/undispatched expiry and already
resolved failures do not add uncertainty. Repeated or stale outcome writes fail token/state/generation guards.
Uncertainty is unresolved dispatch evidence, never proof of actual invocation, Kafka delivery or known failure.

Process cleanup owns the only Wait call. It sends its one process-group termination signal while the child is
still unreaped (including a zombie holding its PID/PGID), then starts Wait. Every completion/cancel path shares
that one-way lifecycle; no numeric group signal occurs after reaping starts. A valid helper reply is emitted only
after transport Send and Close finish; the supervisor terminates even a reply-complete helper before reaping.
The reply determines the observed transport outcome; the supervisor's intentional SIGKILL exit does not negate it.
All IPC work and reaping must still complete within cleanup or admission stays unhealthy with its slot retained.
This preserves the candidate architecture; production packaging/container evidence remains deferred.
