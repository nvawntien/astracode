# Contest lifecycle integration contract

Status: implementation candidate for Codex1 and service-owner coordination. No gateway,
protobuf or permanent event schema is changed by this document. Codex5 owns Contest;
Codex1 owns shared contract/generation and migration coordination; Codex2 owns deployment.

## Compatibility and identities

New public/private Contest operations are **NON-BREAKING additions**. Correcting the
unpromoted schedule Go/JSON candidate from UUID problem strings to positive int64 values
is **BREAKING for that candidate only**, **NON-BREAKING for deployed APIs/events**;
Codex1 concurrence: Issue94 comment7623700329. Existing immutable fixture sources and
their acceptance evidence remain historical; changed code needs its own SQL validation.

`contest_id`, `operation_id`, `user_id`, `registration_id` and `attempt_id` are canonical
nonzero UUIDs. `problem_id` and `submission_id` use the existing owners' positive int64
identities. Never introduce UUID aliases for numeric resources. Public JSON numeric IDs
follow existing service representation; clients must preserve their exact integer value.
Native numeric fields are int64. Schedule/attempt/standings revisions are positive int64;
event revisions retain the permanent decimal-string representation.

All times are UTC RFC3339. Client timestamps never authorize participation or set ranking
time. Contest's owning primary samples time after locking the Contest anchor. The window
is `[starts_at, ends_at)`; existing format remains four distinct DSA problems/90 minutes.

## Public HTTP surface

Use the existing response envelope, pagination and error conventions. Gateway JWT and
current session revocation remain authoritative; no handler trusts identity/role supplied
in JSON. Direct service access must stay inside the existing trusted gateway boundary.
Concrete OpenAPI/router/gateway changes will ship together after owner agreement.

| Method/path | Actor | Behavior |
| --- | --- | --- |
| `GET /api/v1/contests` | public | Paginated confirmed upcoming/running/ended contests; no future problem statements or testcase data |
| `GET /api/v1/contests/{contest_id}` | public | Metadata, confirmed window/revision, participation and completion state; Problem owns statement visibility |
| `POST /api/v1/admin/contests` | admin | Create metadata/draft, title, proposed start, four numeric problem IDs; scheduling remains pending until Problem confirmation |
| `PATCH /api/v1/admin/contests/{contest_id}` | admin | Expected-revision update before start; no unconfirmed schedule represented as active |
| `POST /api/v1/contests/{contest_id}/registrations` | authenticated user | Idempotent current-user registration before exclusive end, with required owning outbox publication |
| `GET /api/v1/contests/{contest_id}/standings` | public | Current reconciled projection, tied competition rank, pending/final state, no freeze |
| `POST /api/v1/submissions` (Submission-owned additive fields) | authenticated participant | Existing payload plus paired `contest_id`/stable `operation_id`; preserve existing practice behavior when omitted |

Contest metadata DTO: `contest_id`, `title`, `starts_at`, `ends_at`, `schedule_revision`,
`state` (`draft`, `scheduling`, `upcoming`, `running`, `reconciling`, `finished`) and
`registered`. A user's registration state requires authenticated lookup; do not cache it
in a shared public response. Results DTO: contest/revision, finalization state, ordered
rows `{rank,user_id,solved,penalty_minutes,problems}` and per-problem
`{problem_id,solved,wrong_attempts,pending,penalty_minutes}`. Public names/profile visibility
must use Auth's existing authorized identity resolver; expose no email/contact details.

## Private Submission → Contest admission

Proposed methods: `AdmitSubmission` and `ResolveAdmission`. Require an authenticated,
authorized Submission workload, bounded 2-second call budget and cancellation. The
application workload label is not a network credential. No public gateway route exists.

Request binding: `{operation_id,contest_id,user_id,problem_id,submission_id}`. Submission
allocates/retains a stable operation and server numeric submission identity before the
RPC. It must not hold a database transaction open while calling Contest. All binding
fields remain immutable on a retry; separate genuine attempts use separate operations.

Successful evidence: complete binding, `registration_id`, `schedule_revision`, `admitted_at`.
Contest serializes schedule/registration/membership/window checks and stores evidence in
its owning transaction before returning it. The same binding recovers the same evidence
after closure; changed binding conflicts. `ResolveAdmission` absent evidence means
UNKNOWN, never evidence that Submission rolled back. Unavailable/timeouts stay unresolved.
Denied/unavailable admission must not turn a contest request into a practice request.

Submission atomically commits the submission, current attempt, admission association and
judge outbox, or rolls them back. Retries recover the original submission, never another
logical acceptance. Keep Judge JobMessage/ResultMessage and AttemptID fencing unchanged.

## Private Contest → Submission reconciliation

Proposed bounded batch lookup by admitted `{operation_id,submission_id}`. Authorized
Contest workload only; never part of synchronous admission. Reply per binding:

- COMMITTED: immutable binding/admission association, original receipt time, current
  attempt UUID/revision and current status/verdict/completion time.
- IN_FLIGHT or UNKNOWN: finalization stays pending; retry the same operation within bounds.
- ABORTED: authoritative terminal no-commit evidence, with the old writer fenced from
  committing. A missing row, timeout or rolled-back individual transaction is insufficient.

The Submission owner must define the durable operation record/fence and batch pagination
before this is wired. No implementation can infer ABORTED from absence or close the
check-to-write race using broker silence. A later current pending attempt replaces a
previous terminal contribution before standings freeze. After finalization, corrections
stay visible for the separately reviewed product policy; no automatic rating reapplication.

## Problem / Auth / event dependencies

Reuse Problem-owned reserve/reschedule/resolve commands with operation, contest, expected
reservation/schedule revision, four numeric problem IDs, start/end and authenticated
scheduling authority. Only complete matching authoritative DSA/reservation evidence
confirms Contest's pending schedule. Problem enforces visibility on every read, including
internal submission metadata, and never reveals official testcase inputs/expected outputs.
No Problem table reads or second reservation authority in Contest.

Auth owns active-user/public-profile visibility and current trusted roles. Codex4/Codex9
coordinate any necessary private identity integration; no new email lookup in Contest.
Codex8 coordinates the existing shared owning outbox and judged producer. Reuse permanent
`astracode.submission.judged.v1` with numeric IDs, contest/admitted-time pairing, current
attempt UUID/revision and DSA track. Consumer deduplication/revision replacement is atomic
with the projection; ambiguous/conflicting evidence requires reconciliation.

Publish registered/starting-soon through the existing accepted shared-outbox mapping.
Publish standings-finalized only with immutable reconciled standings/rating-input identity.
The combined finished fact additionally requires actual rating completion. Email Reminder
stays disabled pending Codex1/Codex9's real native/security/persistence dependencies.

## Owning database and deployment requirements

Only `contest_db` is accessed directly. Existing unpromoted candidate covers Contest
anchor/schedule/registration/reminder authority. `candidate/lifecycle.sql` adds immutable
admissions: globally unique operation/submission IDs, registration/schedule FKs, numeric
problem ID and full evidence JSON preserving timestamp precision. No runtime DDL.

Codex1 reserves **Contest00001** for the initial integrated owning schema and expected-version startup contract (Issue129 comment7624055717); coordinate any00002+ before numbering. It is not installed or published yet.

The integrated owning schema must include metadata, admission operation/projection/finalization,
outbox schema/catalog and later contest-level rating application/history uniqueness. Align
new Goose versions/expected schema with Codex1 before promotion; released owning migrations
and existing frozen fixture records are unchanged. Do not create another shared relay.

Codex2 early inventory: standalone Contest module/process, owning database/Goose-before-start,
private Problem/Submission/Auth clients, existing Kafka/outbox and trusted gateway route
registration. Environment names, ports and image/service registration will be supplied
with the actual runtime; none are enabled by this candidate. Codex3 coordinates frontend
list/detail/register/participate/results/profile composition.

Smoke after runtime wiring: admin selects four DSA problems and confirms a future contest;
user registers, sees statements only at start, submits a wrong and then accepted solution,
observes the five-minute penalty and live rank, retries the same operation without another
submission, is denied at exact end, and sees final results only after authoritative
reconciliation. Reminder unavailability must not block this journey.
