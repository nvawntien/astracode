# Draft outbox observation and recovery contract

**NON-BREAKING additions**: fixed lifecycle gauges/counters and private alert assets; no public metrics listener.
**BREAKING internal operator interpretation requiring review**: M0-14's retry_count >=5 observation can no longer mean
all such work is permanently stopped once transient retries are time-based. Do not silently repurpose it as the new
FAILED count. Preserve the legacy compatibility projection and have M0-14/deployment owners review the distinction.
No changes to M0-14's branch, native runner, dashboards or production configuration in this change.

## Existing M0-14 behavior to retain

- Keep service-specific attempt/correlation hooks, events `outbox.message.broker_acknowledged`,
  `outbox.message.status_update_failed`, `outbox.message.published` and readiness signaling at equivalent transitions.
- Retain private listener, freshness checks, bounded label policy and safe logger. Do not log payload, source,
  account IDs, arbitrary broker/SQL errors or full database reasons.
- Existing compatibility snapshot is owner-local/read-only: Pending = all unresolved legacy-format judge obligations (migrated and newly created),
  Exhausted = that subset with retained total retry count >=5, Oldest = oldest unresolved legacy created time.
  Published records excluded; Exhausted <= Pending. These remain legacy gauges, not all-domain failure counts.
  Core lifecycle gauges cover every publication. New failed states remain included in unresolved observations.
- Preserve observation unavailable/freshness behavior: reset stale gauge series and expose failure, not zero-success.
  Observer must not mutate delivery state or use cross-service databases.

## New lifecycle observations

Proposed contract names for Gate 1 review; changes after approval require an explicit contract update:

| Measurement | Meaning / bounded labels |
|---|---|
| astra_outbox_publications | Gauge by fixed state PENDING, RETRY_WAIT, CLAIMED, FAILED, PUBLISHED; service from configured allowlist |
| astra_outbox_blocked | Count of later obligations blocked by unresolved head, no aggregate IDs in labels |
| astra_outbox_oldest_unpublished_age_seconds | Age in seconds, all streams including failed work; fresh owner snapshot |
| astra_outbox_send_attempts_total | Actual sender attempts by fixed outcome acknowledged/retryable/failed/uncertain |
| astra_outbox_stale_claims_total | Rejected stale state transitions / recovered expired claims, fixed outcome values |
| astra_outbox_snapshot_success / last_success_timestamp_seconds | Availability/freshness of new snapshot, separate from legacy observation contract |

No labels for topic strings supplied by a record, publication/event/Attempt/user IDs, raw errors or payloads.
Counters are process-local; owner-state gauges describe durable current state. Do not sum replica-identical durable
gauges as if they were disjoint work. A private alert expression uses per-service aggregation preserving freshness.

## Alert assets and acceptance

Provide rule assets plus isolated promtool tests, not a production config edit:
- `OutboxDeliveryFailed`: fresh FAILED count >0 for 60s.
- `OutboxDeliveryOverdue`: fresh oldest-unpublished age >300s for 60s; shows missed completeness target, not a claim
  that the submission has reached a terminal verdict.
- `OutboxObservationUnavailable`: expected scrape/snapshot missing, unsuccessful or stale >180s for 60s.

Rules must test absent series, stale-but-positive snapshots, multiple replicas, blocked heads, recovery and clock
boundaries. Owner-approved private evaluator loading and visible firing/resolution are runtime readiness evidence;
having assets or unit results alone is insufficient. Loading/receiver installation belongs to a separately
approved environment operation; no telemetry topology, Azure or native M0-14 fixture changes are authorized here.

## Management boundary

An owner-local CLI, behind authorized management/database access, inspects explicit IDs and requeues FAILED only.
It requires expected generation/state, records a bounded operator action reference and reason category, and prints
no payload or personal data. It never touches published work, bypasses ordering, edits content or bulk-resets the
queue. Permit restart-safe idempotent repetition of the same recovery action. Proposed commands are `outbox-recover inspect --publication-id <id>` and
`outbox-recover requeue --publication-id <id> --expected-generation <n> --action-id <uuid>
--reason-category <dependency_restored|producer_fixed> [--apply]`. Requeue defaults to dry-run; `--apply` requests
one transactional action. Only one explicit publication is accepted per action. Credentials come from the existing
private configuration, not command arguments. Repeating an action ID returns its recorded outcome; reusing it for
a different target/generation is rejected. Inspect prints publication/state/generation/count/timing and sanitized
category, not aggregate/user fields or payload. Do not create a gateway route or assume local DB access is public
authorization. Freeze this interface at Gate 1; changes later need reviewed contract updates.
