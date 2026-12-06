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
  Exhausted = that subset with legacy_retry_baseline + subsequently durably recorded failed sends >=5, Oldest = oldest unresolved legacy created time.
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
| astra_outbox_send_attempts_total | Actual process-local sender invocations, incremented once on entry; no outcome label or no-send validation failures |
| astra_outbox_send_outcomes_total | Process-local observed terminal outcomes acknowledged/known_failure/uncertain, at most one per invocation |
| astra_outbox_stale_claims_total | Rejected stale state transitions / recovered expired claims, fixed outcome values |
| astra_outbox_snapshot_success / last_success_timestamp_seconds | Availability/freshness of new snapshot, separate from legacy observation contract |

No labels for topic strings supplied by a record, publication/event/Attempt/user IDs, raw errors or payloads.
Counters are process-local; owner-state gauges describe durable current state. Do not sum replica-identical durable
gauges as if they were disjoint work. A private alert expression uses per-service aggregation preserving freshness.

## Alert assets and acceptance

Provide rule assets plus isolated promtool tests, not a production config edit:
- `OutboxDeliveryFailed`: fresh FAILED count >0 for 60s.
- `OutboxDeliveryOverdue`: fresh oldest-unpublished age >300s for 60s; shows overdue publication only, not evidence
  that a Submission has met or missed the final-verdict SLO.
- `OutboxObservationUnavailable`: expected scrape/snapshot missing, unsuccessful or stale >180s for 60s.

Rules must test absent series, stale-but-positive snapshots, multiple replicas, blocked heads, recovery and clock
boundaries. Owner-approved private evaluator loading and visible firing/resolution are runtime readiness evidence;
having assets or unit results alone is insufficient. Loading/receiver installation belongs to a separately
approved environment operation; no telemetry topology, Azure or native M0-14 fixture changes are authorized here.

## Management boundary

An owner-local CLI, behind authorized management/database access, inspects explicit IDs and requeues only validated, explicitly recoverable FAILED records.
It requires expected generation/state, records a bounded operator action reference and reason category, and prints
no payload or personal data. It never touches published work, bypasses ordering, edits content or bulk-resets the
queue. Permit restart-safe idempotent repetition of the same recovery action. Proposed commands are `outbox-recover inspect --publication-id <id>` and
`outbox-recover requeue --publication-id <id> --expected-generation <n> --action-id <uuid>
--reason-category <dependency_restored|configuration_restored> [--apply]`. Requeue defaults to dry-run; `--apply` requests
one transactional action. Only one explicit publication is accepted per action. Credentials come from the existing
private configuration, not command arguments. Repeating an action ID returns its recorded outcome; reusing it for
a different target/generation is rejected. Inspect prints publication/state/generation/count/timing and sanitized
category, not aggregate/user fields or payload. Do not create a gateway route or assume local DB access is public
authorization. Freeze this interface at Gate 1; changes later need reviewed contract updates.

## Counter meanings and owner compatibility handoff — M1-13-05

Persist distinct counters: immutable legacy_retry_baseline (old retry_count failure history, not reconstructed sends or proof of broker non-acceptance),
new send_started_count (increment once at the final fenced dispatch reservation, never for scan/claim/renewal),
failed_send_count (durably recorded known sender failure) and uncertain_count (lost/timeout/unknown outcome).
A dispatch reservation followed by a crash before transport invocation is conservatively uncertain; do not report
it as a proven network send. No atomic DB/broker send counter is claimed. Process-local sender-start instrumentation
counts actual invocation only and can lose its last observation on crash. Failed validation/quarantine without
transport increments no send/failure counter. ACK plus failed status write is uncertainty, not proof of rejection.

astra_outbox_exhausted keeps its name, labels, private scope and freshness behavior: outstanding legacy-format
obligations whose legacy_retry_baseline + recorded failed_send_count >=5. It is a historical failure-threshold
gauge, **not** retry termination, actual total sends or the new FAILED count. Uncertain attempts are tracked
separately and never silently converted to known failed sends. Requeue does not reset history; published records
leave outstanding/exhausted projections. FAILED can occur below five failures, and retrying work above five is
not necessarily FAILED. Existing Pending/Oldest remain outstanding legacy-format projections; all-publication
lifecycle gauges expose new streams. Preserve unavailable/stale-series reset semantics.

M0-14 owner handoff: review the existing judging-overview.json “Exhausted pending” panel/help and alert assumptions
against this threshold meaning; use new FAILED/blocked gauges for terminal/quarantine alerts and new sender metrics
for attempt outcomes. No member dashboard/config changes here. Freeze the reviewed compatibility description and
prove threshold-versus-state, restart/baseline and freshness cases before integration acceptance. Deployment owner
separately reviews alert loading. NFR-A03 concerns Submission final verdicts within five minutes: outbox age only
identifies delivery delay and cannot measure or establish final-verdict completeness. Preserve that separate
Submission/result observation and never claim SLO success from relay acknowledgement or queue age.
