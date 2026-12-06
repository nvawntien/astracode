# Draft internal publication contract

Gate 1 draft. No runtime API or schema is implemented here. **NON-BREAKING** legacy judge wire; **BREAKING internal**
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
| full_type / representation_lane | Domain type selects M1-06 payload schema. Lane declares aggregate ordering cohort across fact types/versions. Legacy uses declared judge-job lane without claiming CloudEvents |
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
- `ClaimHeads(ctx, now, limit, owner, lease)` returns independently eligible heads with opaque tokens/generations;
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

Mutable delivery fields: state, generation/token, owner, lease expiry, send count, next due time, ack coordinates,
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
| Permanent failed head | Block that lane; others progress; explicit-ID authorized requeue retains original immutable identity |

No runtime replay of published records, new public admin route or DLT replay product is introduced.
