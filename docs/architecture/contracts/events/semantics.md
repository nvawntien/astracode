# M1-06 semantic handoffs — Gate 1 pending

NON-BREAKING new domain contracts, revised before first release. This does not approve runtime Apply.
Accepted ADR-0005 and ADR-0007 govern ownership, atomic publication, privacy and compatibility.
The local branch predates ADR-0007 acceptance; the normative reviewed baseline is
[accepted ADR-0007 at develop a395294](https://github.com/nvawntien/astracode/blob/a395294d89933c96354ab38512609b1d08178a39/docs/architecture/adr/0007-service-boundaries-and-data-ownership.md#33-admission-closure-standings-and-rating-completion).
Accepted files are not rewritten or merged here.

## Contest lifecycle (G1-01)

Admission closure is the end of eligibility for new contest submissions, not completion of judging.
M2-01 Contest reconciles all admitted logical submissions and their applicable attempts before finalization.
Pending verdicts, missing revision evidence or incomplete reconciliation block finalization, not admission closure.
`astracode.contest.standings-finalized.v1` is produced by Contest/M2-01 in the transaction that freezes
standings and the immutable rating input evidence. Payload: contest ID, positive `standings_revision`,
`rating_input_id`. The input identifies the admitted submission set, applicable attempt revisions, verdicts,
trusted ranking times, eligibility snapshot and final ordered standings in Contest-owned storage. No user list is put in Kafka.
M2-03 rating and M3-04 Analytics consume it. M2-01 can complete without M2-03 deployed.

`contest.finished.v1` retains ADR-0007's combined meaning: standings AND rating application are final.
Contest/M2-03 commits rating history/application, marks combined completion and atomically records the fact
and publications. It includes the SAME standings revision and rating input identity, plus
`rating_application_id`; its durable application evidence also fixes the eligibility snapshot and algorithm version. Normal rating application is durably unique per contest, not per event or revision.
Replays and duplicate facts cannot apply ratings again. Rating pending/failure leaves finished absent;
standings-finalized remains valid. A new revision is NOT authorization for rerating. Post-finalization
correction/rerating is unspecified and requires a separate approved policy; do not emit replacement snapshots
or apply a second normal rating job. Both events use contest UUID subject/key; `time` is their committed
transition time. Fact ID stays stable on redelivery; no event is generated merely because the clock closes.

## Judged applicability (G1-02)

Current code: `services/submission/internal/application/usecase/result/apply_judge_result.go` locks the
submission, checks CurrentAttemptID equality and ignores terminal duplicates; the attempt row has an internal
int64 database ID but the public AttemptID is a UUID. No existing published revision is claimed.
M2-01 Submission integration must assign `attempt_revision` monotonically per logical submission when
selecting a new current attempt, in its owning transaction, and preserve it in the verdict fact.
The decimal-string revision has range 1..9223372036854775807, never wraps and is compared as an integer.
The same revision cannot identify two attempts or conflicting verdicts. Revision allocation, current-attempt
fencing, verdict and required publications must have transactional evidence in that owning change.
No judge command/result wire changes are required or authorized here.

| Identity/time | Authority and use |
|---|---|
| submission_id | Logical submission; Analytics counts once; Contest contribution replacement key |
| attempt_id | Judge AttemptID, preserved from current-attempt fence; not sortable |
| source + id | Committed verdict fact; stable across representations/redelivery |
| attempt_revision | Submission-owned applicability order, not Kafka arrival order |
| submitted_at | Original Submission receipt time, immutable across rejudges; practice activity bucket |
| admitted_at | Trusted Contest admission evidence returned by Submission → Contest check, required with contest_id |
| completed_at | Submission's verdict completion transition time; envelope time is fact occurrence |
| Contest ranking time | Contest-authoritative admission record and accepted ranking rules; never inferred from event arrival, UUID or completion time |

Consumers retain the greatest applicable revision per submission and replace the old contribution rather than
increment totals on rejudge. Duplicate same fact is a no-op. Lower revision arriving late is ignored. Equal
revision with differing attempt/verdict is quarantined and requires authoritative reconciliation, even when AttemptID is equal. A changed verdict under the same fact ID violates immutable fact identity; it is not a valid duplicate and also requires reconciliation.
A higher completed revision alone cannot prove there is no still newer pending attempt. M2-01 reconciliation
must obtain Submission-authoritative current revision/status for the admitted set through the accepted ADR-0007 §3.3 Contest → Submission background/recovery query dependency before freezing standings. Missing evidence blocks
finalization; timestamps are not fallback authority. Detailed API fields, authenticated Contest service identity/authorization, bounded deadlines and safe bounded retries are M2-01 contract obligations;
not a new Notification dependency or an implemented endpoint. Late verdicts after admission closure can update
an already admitted contribution before finalization. Events cannot admit unregistered/out-of-window work.
After finalization, conflicting/rejudged facts are held for review under the unresolved correction policy.
Out-of-order replay computes the same current projection; incomplete historical revision evidence requires
reconciliation, never guessing.

## Reminders and rescheduling (G1-03)

Contest/M2-01 owns scheduling. Logical reminder uniqueness is `(contest_id, schedule_revision, user_id,
30-minute-reminder)`. Contest persists this unique obligation and a `reminder_id` in the same transaction as
its fact and publications. Advisory job locking alone is insufficient: concurrent/repeated schedulers conflict
on durable uniqueness and reuse the existing fact ID, not allocate another one. Subject/key remain contest UUID.
Notification/M1-10 additionally deduplicates effects by logical reminder identity and channel as well as fact ID.
A genuinely new reminder requires a new Contest schedule revision, not a scheduler restart or a retry.
`starts_at` is the schedule snapshot, `remind_at = starts_at - 30 minutes`, `expires_at = starts_at`.
Do not create before remind_at or at/after expiry. A replay keeps those values and never extends eligibility.

A reschedule increments a durable schedule revision, even if a later reschedule returns to an old start time.
Both earlier and later reschedules invalidate pending reminders of the prior revision. No old pending retry
may proceed merely because its old starts_at is still in the future. Claimed work must revalidate before the
external effect; after SMTP has started an already accepted handoff cannot be recalled. In-app and email
channel policy must explicitly distinguish pending cancellation from an irreversible accepted effect.

**Approval blocker:** accepted ADR-0007 does not authorize Notification → Contest synchronous validity checks.
Alternatives for Orchestrator/M2-01/M1-10 review: (A) a separately approved private validity query with timeout,
service authorization and fail-closed sending; (B) a Contest-owned delivery authorization protocol/ordered
schedule projection with evidence closing the race between reschedule and send. A plain asynchronously updated
cache alone does not close that race. No new RPC/event is silently approved here. Managed reminder delivery
stays disabled until a reviewed validity mechanism exists.

Late registration after the 30-minute point and rescheduling into that interval need a product decision:
(A) only recipients registered by remind_at receive that schedule's reminder; (B) send catch-up reminders
before start to late registrants/newly scheduled recipients. Neither is selected. Before remind_at,
registered recipients are eligible at the normal 30-minute trigger. After start no reminder/retry is eligible.
Within the allowed window retry only a still-current revision and an eligible recipient, bounded by expiry;
SMTP uncertainty has the separate Proposed ADR-0009 policy. Fixtures illustrate identity/validity constraints,
not approval of catch-up or concurrency implementation.

## Moderation and producer ownership (G1-06)

Proposed owner-controlled F-21 detail path: Notification stores only content/review/decision identifiers and a
controlled category; its notice links the authenticated author to Problem's own review detail UI/API.
Problem authenticates gateway-derived identity, checks current ownership and content visibility on every read,
then verifies review and decision belong to that content. An author may read their own historical decisions;
Moderator/Admin access requires independent staff permission. IDs in a link confer no authorization.
A decision is immutable history, not overwritten by a later review. A change of owner, deletion or visibility
restriction must fail closed unless an explicitly reviewed historical-access rule authorizes disclosure.
Problem returns only authorized reason/comment, never premium content, diagnostics or other authors' data.
Missing/unavailable details show a generic outcome and retry link; no cached free text in Notification or Kafka.
This is a proposed M1-07/M1-10 UI-to-Problem handoff, requiring that owner's API review, not an added
Notification-to-Problem RPC. The existing moderator count dependency remains solely the digest query.

Auth owns registration and verification transitions and must create their facts/publications atomically.
The canonical plan assigns entitlement emission to M1-04 but assigns no registration/verification publication
task. Orchestrator must assign an explicit Auth-owned follow-up or approved scope refinement; M1-06/M1-10
cannot claim it implemented. No sign-in/session activity event is invented here.

## Relay seam and committed integration baseline

Reviewed M1-13 PR #89 at `db21357d0f661e6ba4d6a6668a0a5498c3f4f111` (contracts/relay.md and handoffs.md):
M1-06 owns semantics/schema/allowlist/65,536 raw-byte validation. M1-13 owns durable publication IDs,
claims, retries and recovery. Fact `(source,id)` differs from publication `(fact,destination,full versioned type)`.
State change, fact identity and ALL required version publications commit atomically; invalid schema/routing/key,
revision metadata or oversize bytes reject the whole transaction. Stored bytes are immutable. Corrupt persisted
obligations quarantine visibly; no silent editing, skipping ordering barriers or generating replacement facts.
A representation lane is resolved by M1-13's versioned reviewed registry from producer, aggregate kind and
full fact type; it is NOT an independent lane automatically derived from each full type. Different types in
the same ordering cohort share the appropriate representation lane. The table below gives event-side
expectations for all 14 types; these fields are registry metadata, not additional CloudEvents payload fields.
M1-13 owns concrete lane identifiers, registry versions, sequence allocation, claims and runtime enforcement.
An earlier failed/leased/retry-wait publication blocks later facts across types in that same destination/lane
and aggregate stream. Same key across topics or distinct cohorts does not create a total order. Consumers still
handle replay/out-of-order facts and persist effect deduplication across version switches. Unsupported versions
and malformed supported facts create no effect marker. Required version evolution follows ADR-0005's parallel
release and all-consumer migration gate. Runtime crash/restart/atomicity evidence belongs to each owner.

M0-14 committed correlation contract at `8af49e2406530d5522af4c500427d20924126884` read from origin/feature/observability-baseline: request provenance is
not established by AttemptID/fallback equality. Preserve canonical known request IDs only; no legacy judge edits.
M1-03 committed contracts at `33b259473cc7d07b012842de92417b44fe25190f` (contracts/README.md,
contracts/problem.openapi.yaml and integration.md) support exactly `dsa` and `beyond-leetcode`.
Accepted ADR-0007 §4/§4.1 at a395294 supplies the committed M1-04 TrackAccess handoff; no separate M1-04
change/contract was found in the fetched refs. Its readiness is not asserted. `system-design` is reserved and
unsupported, including for staff. Problem owns classification; M2-01/M1-08 capture it through reviewed metadata.
Both judged and quiz schemas use only the two supported values. Contest-scoped judged facts require `dsa` plus
`contest_id` and `admitted_at` together; a practice fact carries neither contest admission field. Beyond-LeetCode
practice facts require M1-04 enforcement/readiness in their producing changes; schema acceptance does not
activate premium practice or relax current M1-03 containment. Unknown classification is never default DSA.
No other worktree was entered or modified. Planned integration-events.md is absent; no such artifact is claimed.


### Event-side aggregate kinds and ordering cohorts (G1-07)

All rows refer to v1 representations in the producer's registered topic. Within each producer/kind/key,
rows with the same cohort MUST map to the same v1 representation lane. The displayed cohort names are semantic
handoff identifiers, not concrete lane IDs or caller-supplied routing options. Full type still selects schema.

| Full type | Aggregate kind | Aggregate key | Ordering cohort |
|---|---|---|---|
| astracode.problem.content-submitted.v1 | payload content_kind: problem or quiz | content_id | content-review |
| astracode.problem.pre-check-completed.v1 | payload content_kind: problem or quiz | content_id | content-review |
| astracode.problem.review-pending.v1 | payload content_kind: problem or quiz | content_id | content-review |
| astracode.problem.moderation-decided.v1 | payload content_kind: problem or quiz | content_id | content-review |
| astracode.quiz.answered.v1 | quiz-attempt | quiz_attempt_id | quiz-evaluation |
| astracode.submission.judged.v1 | submission | submission_id | submission-verdict |
| astracode.contest.registered.v1 | contest | contest_id | contest-lifecycle |
| astracode.contest.starting-soon.v1 | contest | contest_id | contest-lifecycle |
| astracode.contest.standings-finalized.v1 | contest | contest_id | contest-lifecycle |
| astracode.contest.finished.v1 | contest | contest_id | contest-lifecycle |
| astracode.learning.node-completed.v1 | roadmap-node | node_id | node-progress |
| astracode.auth.user-registered.v1 | user | user_id | account-lifecycle |
| astracode.auth.user-verified.v1 | user | user_id | account-lifecycle |
| astracode.auth.entitlement-changed.v1 | user | user_id | account-lifecycle |

Content kind is part of stream identity; content review cycles cannot escape failed older work by changing
review_id. Different users' node completions retain the existing node key, so the stream is intentionally
coarser than a user/node effect. Contest registrations, reminders and finalization share their contest lane;
a failed reminder publication can block later publication in that lane, not the independent durable standings
transition itself. This coupling is explicit; M1-13 recovery cannot silently skip the failed head. Neither
schedule_revision nor attempt_revision nor an event-name suffix may be used to bypass a barrier.

Version siblings share fact identity/sequence/key, have independent publication identities/status and require
explicitly reviewed representation-lane mapping for dual publication. No v2 lane is authorized by this v1 table.
M1-13's uniqueness `(fact_id, destination, lane)` prevents two outputs of one fact occupying one lane/sequence;
version migration must allocate reviewed sibling representation lanes or another separately reviewed grouping,
not weaken uniqueness. Distinct lifecycle transitions remain distinct facts. Mapping changes must quiesce,
drain/resolve old barriers and preserve sequence through M1-13's fenced registry-version migration; no per-type
lane suffixes, automatic rebucketing or incompatible mixed active mappings. Real mapping integration/atomicity
and cross-type failed-head tests belong to M1-13 and the producing changes, not M1-06 runtime implementation.

### Pending decision record and authorization linearization

Round 2 reviewer recommendations are recommendations only. Restricted background-only Notification → Contest
validity authorization and catch-up reminders before start are the recommended options, alongside the Proposed
ADR-0009 uncertainty policy, Problem-owned detail API, Auth publication follow-up and M3-04 KPI handoffs.
No recommendation is accepted here. M1-10/M2-01 and Orchestrator must record a supplemental architectural
decision for any new synchronous dependency; accepted ADR-0007 is immutable. ADR-0009 does not implicitly
authorize a Notification → Contest RPC. Problem details remain an authenticated UI/client → Problem read,
not a new Notification → Problem RPC; its detailed authorization/API contract remains M1-07-owned.

For the recommended authorization option, the reviewed protocol must identify a durable linearization point
serialized with Contest schedule changes and recipient eligibility. It must bind logical reminder, schedule
revision, recipient, channel, expiry and one permitted attempt to recoverable authorization evidence. A bare
read followed by send permits a reschedule race and is insufficient. The decision must specify whether
rescheduling waits for an authorized attempt, revokes unstarted authorization under a proven fence, or treats
an authorized handoff as irrevocable at the defined point. A short-lived token alone cannot revoke a paused
sender. Both owners must define stale workers, uncertain replies, crash/restart recovery, bounded authorization
lifetime, cancellation/cleanup and inability to establish validity; fail closed without automatic resend of
an uncertain SMTP attempt. No claim is made that such a protocol exists or is implemented.

The alternative remains a Contest-owned authorization/projection protocol with equivalent race evidence;
an asynchronously refreshed schedule cache is insufficient. External SMTP handoff is not atomic with Contest's
schedule transaction; already accepted mail cannot be recalled. The product decision must acknowledge that
boundary and any authorized-but-in-flight effect across reschedule. Catch-up behavior for late registrations
and rescheduling inside 30 minutes still needs explicit eligibility/cutoff approval and must preserve start-time
expiry. Managed delivery stays disabled until these decisions and M1-10/M2-01 acceptance evidence exist.
