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
revision with differing attempt/verdict is quarantined and requires authoritative reconciliation.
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

Reviewed M1-13 PR #89 at `3df0fbf4fc809284aaa8418d450339b0fce67c05` (contracts/relay.md and handoffs.md):
M1-06 owns semantics/schema/allowlist/65,536 raw-byte validation. M1-13 owns durable publication IDs,
claims, retries and recovery. Fact `(source,id)` differs from publication `(fact,destination,full versioned type)`.
State change, fact identity and ALL required version publications commit atomically; invalid schema/routing/key,
revision metadata or oversize bytes reject the whole transaction. Stored bytes are immutable. Corrupt persisted
obligations quarantine visibly; no silent editing, skipping ordering barriers or generating replacement facts.
Ordering lanes distinguish destination/type/aggregate: same aggregate key across versions; an earlier blocked
publication prevents later bypass in its lane. This is not total order across types/topics. Consumers still
handle replay/out-of-order facts and persist effect deduplication across version switches. Unsupported versions
and malformed supported facts create no effect marker. Required version evolution follows ADR-0005's parallel
release and all-consumer migration gate. Runtime crash/restart/atomicity evidence belongs to each owner.

M0-14 committed correlation contract at `8af49e2406530d5522af4c500427d20924126884` read from origin/feature/observability-baseline: request provenance is
not established by AttemptID/fallback equality. Preserve canonical known request IDs only; no legacy judge edits.
M1-03 committed track design at `d9d42fddc4b8ba45e80c8fd7fddc1d5119c092ec`: Problem owns classification;
M2-01/M1-08 capture track through their reviewed metadata paths. Unknown classification is not default DSA.
No other worktree was entered or modified. Planned integration-events.md is absent; no such artifact is claimed.
