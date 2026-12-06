# ADR-0014 — Durable contest reminder authorization

| Field | Value |
|---|---|
| Status | Proposed — protocol requires independent review |
| Date | 2026-12-06 |
| Approved direction | Orchestrator D01/D02: restricted background Notification → Contest authorization; bounded old-schedule completion and catch-up reminders |
| Implements | F-21; supplements accepted ADR-0007 without rewriting it |
| Owners | M2-01: Contest protocol/storage; M1-10: Notification delivery/fencing and channel effects |
| Review | Independent architecture review before protocol acceptance or runtime implementation |

## Context and approval boundary

Independent Round 3 review passed M1-06 `a7743a5890d01892a3545b0502ff5743448e1ff8` and M1-11
`46297e3d612da09ef9c940496803cfd1230f85de`. The Orchestrator subsequently approved D01–D06 and the
shared SMTP transport/uncertainty trade-off. This record proposes the detailed D01 protocol; approval of the
direction is not independent approval of this new protocol. ADR-0009 records transport architecture acceptance.
Accepted [ADR-0007](0007-service-boundaries-and-data-ownership.md) retains service ownership and core-journey
isolation. This supplemental decision adds only a restricted background dependency, never a core request path.

Number allocation: fetched committed refs and active PR heads were checked; highest ADR identifier was 0013.
No committed 0014 existed, including PR #91 workload work. This file reserves 0014 on existing draft PR #90;
refresh that check before merge if another ADR appears. No other owner's branch/worktree was modified.

## Approved business semantics

Contest owns schedule revision and registration eligibility. A logical reminder is uniquely
`(contest_id, schedule_revision, user_id, 30-minute-reminder)`. Normal and catch-up triggers are the SAME kind,
not two independently deliverable reminders. Contest records one reminder UUID, one fact UUID and all required
publications atomically, preserving that identity across concurrent/repeated scheduling and replay.

The normal trigger is `starts_at - 30 minutes`. Eligible late registrants can receive catch-up before start;
a reschedule into that interval can create the new revision's catch-up obligation. Both use the same uniqueness
constraint and original trigger/expiry fields. No obligation is newly eligible at/after its revision's start.

Authorization linearizes in Contest BEFORE physical delivery. A legitimately authorized attempt remains valid
within its immutable bounded window after a reschedule. The Orchestrator accepts that its old-schedule reminder
may arrive after rescheduling. This never permits a new authorization for an obsolete revision, extends a
window, transfers a permit to a stale/new worker, or authorizes another physical attempt. New schedule revisions
represent genuine scheduling transitions, not an escape from delivery history. In-app and email have separate
authorizations/effect histories; SMTP failure does not suppress in-app delivery.

## Options

| Option | Disposition |
|---|---|
| Read current schedule or cache, then send | Rejected: reschedule can commit between read and send; no durable authority or recovery identity |
| Revoke every authorization upon reschedule | Not selected: requires stopping already handed-off external work; SMTP cannot be recalled atomically |
| Durable per-attempt authorization, bounded completion across reschedule | Approved architecture direction; detailed protocol below remains Proposed |

## Protocol identities, evidence and limits

The following are protocol concepts and native typed fields, not changes to protobuf, routes or Kafka payloads.
M2-01/M1-10 must publish the classified private RPC contract and establish protobuf tooling before implementation.
New methods are proposed NON-BREAKING private additions; no public route or anonymous caller is authorized.

| Evidence | Binding / authority |
|---|---|
| reminder_id and logical tuple | Contest-owned, unique across normal/catch-up executions for one revision/recipient/kind |
| channel | Exactly in_app or email; prevents one channel from consuming the other's authorization |
| delivery_id | Notification's durable logical channel effect identity; duplicate facts map to the same delivery |
| attempt_id | Notification UUID allocated durably before RPC; one proposed physical attempt, distinct from Judge AttemptID and event/publication UUIDs |
| worker_fence | Notification-issued immutable execution generation/owner identity; opaque to Contest, bound to the grant and enforced by Notification |
| authorization_id | Contest UUID identifying durable authorization evidence, not a bearer credential |
| authorized_at, starts_at, not_after | Contest server time and immutable revision snapshot; deadline is exclusive |
| predecessor and outcome evidence | Notification-owned terminal attempt record; required before a safe new retry authorization |

Proposed concrete bounds for independent review: authorization lifetime at most **30 seconds**;
`not_after = min(authorized_at + 30 seconds, revision.starts_at)`. The entire physical operation, including
connection setup and bounded cleanup, must finish/cancel by not_after; start is prohibited at or after either
not_after or the applicable starts_at. The applicable contest-start deadline is the grant's captured revision
start, even if a later revision starts earlier. This is the approved bounded old-schedule trade-off, not an
extension to a new start or a grant renewal. Client deadlines/transport timeouts can only shorten the window.

Authorization/recovery calls use at most 2 seconds per call and 5 seconds total per operation, at most three
idempotent calls, bounded backoff and remaining delivery expiry. Exact deployment budgets may be reduced;
increasing the 30-second grant bound requires reviewed protocol amendment. Contest uses its transaction clock;
Notification must validate trusted clock health and conservatively map the remaining absolute deadline to a
monotonic local timer with an approved skew allowance. Unknown/unbounded skew fails closed. M1-10/M2-01 must
supply measured skew/cancellation evidence before activation; time agreement is not inferred from a token.

## Operations and durable linearization

### AuthorizeReminderAttempt

Request binds the entire logical tuple, reminder_id, delivery_id, channel, attempt_id, worker_fence and optional
predecessor/outcome evidence. No address, body, free text or credential is carried. A changed binding for an
existing attempt is a conflict, not a new idempotency request.

Contest executes one owning transaction, serialized against schedule/registration changes and competing channel
authorizations. It locks the contest schedule and logical reminder/channel history in a consistent order:

1. Authenticate and authorize the Notification service and validate identifiers/bounds. Derive authority from
   the service identity, never user-supplied headers or possession of an authorization UUID.
2. If this attempt/binding already has a decision, return that immutable decision, including an existing grant
   from an older revision. This is recovery, not a new authorization; do not refresh authorized_at/not_after.
3. For a NEW grant, require current confirmed schedule revision, matching reminder obligation, eligible registered
   recipient, server time at/after the 30-minute trigger and strictly before starts_at. Unconfirmed/obsolete
   schedules, unknown eligibility or an unresolved competing predecessor deny/defer without granting.
4. At most one outstanding grant may exist per logical reminder/channel. A previous committed effect,
   relay acceptance or indeterminate attempt prohibits another grant for that delivery. A new attempt requires
   durable proof of transient non-acceptance or conclusively NOT_STARTED cancellation under Notification's
   execution fence. Claim expiry, RPC timeout and absence of an accepted record are not such proof.
5. Insert immutable grant/binding/deadlines and commit. **That commit is L, the authorization linearization point.**
   A reschedule that commits first prevents a new old-revision grant. A grant that commits first survives a
   subsequent reschedule until its fixed deadline. Both serialization orders are legitimate and testable.

A definitive denial has a sanitized category and immutable attempt decision; retrying that attempt cannot turn
it into a new grant. A transient infrastructure failure with uncertain commit is resolved using the SAME attempt
identity. Auth account eligibility is separately checked by Notification immediately before email, as required
by ADR-0007; Contest does not read Auth/Notification databases or synchronously call Notification back.

### ResolveReminderAttempt

Authenticated Notification queries its attempt identity and complete binding. Contest returns the exact durable
grant/denial/outcome, or UNKNOWN when no decision is visible. UNKNOWN is not permission to send. A bounded retry
of Authorize with the same binding is safe: uniqueness and transaction serialization return/create at most one
decision, even if the earlier call is still completing. If resolution cannot establish a valid grant, do not
start delivery. A lost response never justifies a new attempt ID. Recovery can return an expired grant as audit
evidence, never renewed execution permission. Concurrent conflicting bindings receive a conflict without details
of another recipient. Retention covers all possible retry/replay/recovery windows; no identifier reuse after purge.

### RecordReminderAttemptOutcome

Notification first persists its durable local outcome, then reports the same attempt/grant/binding and a bounded
category idempotently to Contest. Permitted outcomes: NOT_STARTED, TRANSIENT_NOT_ACCEPTED,
PERMANENT_NOT_ACCEPTED, RELAY_ACCEPTED (email), EFFECT_COMMITTED (in_app), INDETERMINATE. Reports are evidence
assertions from the authenticated owning service, not raw SMTP replies, addresses or arbitrary caller claims.
Contest retains the immutable history and rejects conflicting outcomes for review; a late accepted report must
never overwrite conflicting uncertainty automatically or open another retry. Unknown/conflicting evidence
blocks new grants. Notification remains authoritative for delivery/channel status; reporting is recoverable
coordination, not a distributed transaction. A lost report is retried with identical evidence; no report ACK is
needed to preserve a locally committed outcome, and no new attempt is allowed while the predecessor is unresolved.

A retry authorized after definitive transient non-acceptance is a NEW attempt with its own grant, only while the
same revision is still current and before its original start. No new old-revision grant is possible after
reschedule, even with safe non-acceptance evidence. Accepted/indeterminate deliveries never automatically retry.
An unused expired grant does not alone prove NOT_STARTED. New genuine revision obligations are distinct logical
reminders under D02; event-ID churn or fabricated revisions cannot reset the old delivery's history.

## Notification execution and stale-worker fencing

1. Durably select one logical channel delivery, obtain an exclusive local claim/generation and allocate attempt
   identity/binding before RPC. Store grant evidence only by conditional update under that same current fence.
   A late RPC response cannot update a newer generation or confer authority on a stale worker.
2. After any required eligible-address lookup, obtain/recover the grant. Recheck claim, immutable binding,
   remaining deadlines and local eligibility before handing execution to Notification's controlled channel
   adapter. For granted old revisions, do not deny solely because a later schedule exists; L governs validity.
3. The single execution entry point atomically changes local READY to MAY_HAVE_STARTED under the live fence,
   checking the bound attempt/grant and deadline. It commits durable intent BEFORE any SMTP/network work.
   Only that winning transition may hand this attempt to the bounded transport controller. A stale worker,
   duplicate RPC response or another scheduler cannot independently call SMTP using an authorization UUID.
4. The controller owns the one permitted session and credentials, admits no duplicate launch, checks expiry at
   the actual I/O boundary and after pauses, and enforces the earliest caller/SMTP/grant deadline with cancellation,
   socket closure and bounded cleanup. Ownership renewal failure stops new I/O and cancels the session. Workers
   must not bypass this entry point or retain reusable credentials/launch capabilities after losing ownership.
5. Lease expiry is NOT proof a previous sender stopped. Never hand a possibly running attempt or its grant to a
   new worker. A restarted controller does not launch MAY_HAVE_STARTED work. If a prior controller cannot be
   proven stopped/fenced, suppress takeover sending; retain uncertainty and surface it. Fresh generations cannot
   reuse old grants. This may miss a reminder, as approved under D03.
6. A conclusively unstarted READY attempt can be cancelled by conditional update before the launch transition;
   only that evidence permits NOT_STARTED. Once intent/launch may have occurred, lack of a durable outcome is
   INDETERMINATE. A crash after DATA acceptance before recording acceptance must not cause automatic resend.

The database transition is not physical SMTP execution. Neither Contest L nor Notification intent is atomic with
a network side effect. A database fence or an expiring token alone cannot prevent a paused process from later
using an uncontrolled socket; M1-10 must demonstrate controller fencing, deadline enforcement and safe cleanup
with paused/stale workers before enabling sends. If that proof is unavailable, managed delivery remains disabled.
No exactly-once mailbox delivery or physical simultaneous clock-boundary atomicity is claimed.

In-app writes use the local transactional uniqueness/effect fence and bounded grant; email uses the shared
transport with classified DATA outcomes under ADR-0009. The two effects do not share a failure transaction.
No database/business transaction is kept open across SMTP or a remote RPC.

## Race and recovery acceptance matrix

| Scenario | Required result / owner evidence |
|---|---|
| Reschedule before L | Old revision gets no new grant; pending old work closes; new revision can trigger normal/catch-up under D02 |
| Reschedule after L, before physical execution | Existing properly fenced attempt may execute within its ORIGINAL bound; user-visible old schedule is an approved trade-off |
| Earlier new start crosses old grant window | Original applicable deadline remains fixed; no extension/new old-revision grant; new revision is independently eligible only before its own start |
| Lost grant response; same request retried | Same durable decision and deadlines; no new authorization/attempt; no sending without evidence |
| Uncertain call resolves UNKNOWN | Only same-ID bounded authorize/resolve permitted; never infer denial/success or switch IDs |
| Concurrent normal/catch-up schedulers | Same logical reminder/fact; one logical channel effect and one outstanding attempt grant |
| Worker loses claim before intent | Cannot launch; late grant response fenced out; proven cancellation may report NOT_STARTED |
| Worker paused after intent or physical start | No takeover send; deadline/controller cancels; unknown outcome becomes INDETERMINATE, never automatic resend |
| Accepted DATA then QUIT fails / crash before status | Positive DATA acceptance retained where available; otherwise indeterminate; no duplicate retry |
| Known transient non-acceptance, revision still current | Durable outcome + new bounded attempt/grant may retry under budgets |
| Same evidence after reschedule/start | Audit/report recovery allowed, new obsolete/expired authorization forbidden |
| Recipient/Contest/Auth unavailable | Fail closed for new execution; defer only within budgets; core journeys and independent in-app channel continue |

M2-01 supplies real serialized transaction/idempotency and reschedule race tests. M1-10 supplies transport,
worker pause/restart, stale-fence, clock/deadline, Auth regression and channel independence tests. Synthetic
contract fixtures are illustrations, not durable/runtime acceptance evidence. Cancellation or withdrawal
features not defined by current product policy must be reviewed by M2-01 before their reminder behavior is
activated; do not extrapolate the approved reschedule trade-off to a new feature silently.

## Security, privacy and rollout gates

Use certificate-verified encrypted internal transport, authenticated Notification service identity and
per-method authorization scoped to background reminder delivery. No public gateway route; no new trust in
caller-controlled X-User headers. IDs/bindings are necessary private state, not permission for public reads.
Rate/concurrency bound the authorization API and delivery queues. Errors expose sanitized bounded categories;
no addresses, comments, tokens, bodies or unbounded identifier labels in Kafka/telemetry. Each service owns its
own database/migrations; none are introduced here. Follow ADR-0011 for future owning schema changes.

Before runtime: independent protocol review and acceptance, reviewed M2-01/M1-10 RPC/native field contracts,
service identity/auth/deadline verification and durable protocol tests. Before managed email: all ADR-0009
capacity, security, quota, Auth-isolation and owner readiness gates. No infrastructure, runtime Apply, deployment
or activation is authorized by this Proposed ADR. It does not change M1-13 lane/outbox contracts or rating policy.
