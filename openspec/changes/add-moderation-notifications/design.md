## Context

See [proposal.md](proposal.md), [NC-03/04](specs/notification/spec.md) and assignment [Issue97](https://github.com/nvawntien/astracode/issues/97).
Read [shared design](../../../docs/architecture/notification/design.md),
[persistence/ports](../../../docs/architecture/notification/persistence.md),
[event integration](../../../docs/architecture/contracts/notification/README.md#event-integration),
[accepted registry](../../../docs/architecture/contracts/events/registry.json), Accepted ADR0005/0007/0011 and
Proposed ADR0015. NFR-R04/privacy/recovery obligations in the proposal apply; tasks.md owns verification.
Foundation decoding/transaction/native ports exist at the approved local baseline, not live Problem/Auth servers.

## Goals / Non-Goals

Deliver safe author history and daily authoritative count-only digest. No detail/comment storage, Notification
moderation-detail RPC, cross-service SQL, producer/server implementation, SMTP, Contest or business activation.
B01/B02 need no live directory; unavailable external native sets gate only affected adapters and real acceptance.

## Decisions

### Boundaries and reusable interfaces

Own services/notification/internal/application/usecase/moderation/ and digest/; adapter/inbound/kafka/moderation*.go;
adapter/outbound/persistence/postgres/moderation*.go and digest*.go and matching tests. After native owner review
only, own adapter/outbound/auth/digest_directory*.go and problem/review_counts*.go. Abbreviated paths are under
services/notification/internal. No shared Actor/entity/port/testkit/base-frontier/transaction/schema, migration,
CI/harness, proto, runtime composition, UI or Auth/Problem server edits. A feature-private digest port can live
beside its usecase, without inventing a shared wire contract or changing frozen signatures.

Kafka adapters decode/select and delegate typed facts. Usecases map/orchestrate; EffectWriter performs only
owning SQL within the provided pgx.Tx and never commits its caller's transaction or does network work. Reuse
base.Decoder, entity.Fact/Effect/Reference/CountsSnapshot/RecipientPage, outbound.EffectUnitOfWork,
postgres.Store/EffectWriter, base.Frontier and testkit.Clock/MemoryTransactions/RPC/EventRecord/EventAssets.
ReviewCountsReader.Snapshot(ctx,requestUUID,dueAt) and DigestRecipientDirectory.ListSnapshot(ctx,requestUUID,
snapshotUUID,dueAt,pageToken) are existing internal ports, not proof of approved external protobuf.

### B01 — safe immutable fact mapping

Consume only astracode.problem.pre-check-completed.v1 and astracode.problem.moderation-decided.v1, source
astracode/problem-service, topic astracode.problem.events, exact subject key, shared content-review cohort.
Reuse accepted JSON schemas directly; do not copy or modify them. The decoder already validates raw bytes,
routing, exact numeric identity and optional compatibility. Payload.user_id is recipient, not a directory.

Failed precheck maps to PrecheckFailed; passed/system_error yields no failure notice. Approved/changes_requested/
rejected decisions map to matching entity.Kind; rejected keeps required controlled reason_category. Retain
content_kind, exact Fact.Subject text, review/decision UUIDs. Problem IDs can exceed2^53; quiz IDs are UUIDs.
No decision_id invented for precheck, no comment/diagnostics/premium text/title/address/URL projection. Output is
a declarative effect plan, not persistence/send. Distinct decisions remain separate historical notices; no
arrival-time current-winner replacement. Fact identity is source+id, not broker/publication identity.

### B02 — atomic fact/effect/version/disposition and offsets

Observe broker records through the shared claim-generation Frontier. Apply accepted plans, including no-effect
passed/system_error, through ApplyFactOnce with completed disposition. Unsupported/unselected/malformed/routing
mismatch uses existing sanitized disposition path without business dedup. Mark durable only after successful
commit; acknowledge only the contiguous durable observed prefix. DB failure leaves unresolved work; old rebalance
generation cannot acknowledge, and feature code never calls MarkMessage for a later completed record. Serial
processing per partition is the baseline; do not invent another concurrent offset protocol.

Foundation Store inserts fact/effect receipts, orders recipient locks and supplies the same transaction to the
feature moderation EffectWriter. Writer validates in_app/kind, inserts matching inbox target/origin/reference,
then increments recipient version in that transaction. Bind validated Fact context immutably per call if needed;
never shared mutable lastFact or a second transaction/commit. This is independent of Inbox's unmerged reader.
Schema2's deferred exact-target constraints remain active. Known identical duplicates recover existing effects;
conflicting known fields yield ErrConflict, rollback and no overwrite. No dedicated conflict disposition exists
in schema2: its owner-controlled classification remains unresolved; do not add an enum, raw DLT or success ack.
An unresolved observed record cannot be skipped by later records in its partition. Correlation uses only validated
provenance. Concrete contract blockers belong in progress.md, not a guessed runtime policy.

### B03 — due window, session lock and run fencing

Use injected clock to calculate local date,09:00 due and exclusive09:15 cutoff in Asia/Ho_Chi_Minh, including
UTC/local boundaries. No historical daily backlog. A dedicated PostgreSQL session holds the nonblocking
advisory lock for digest-kind/date throughout a run; do not return a session-locked connection to the pool.
Lock loss cancels outstanding RPC/admission and prevents writes; reacquisition needs reviewed persisted fencing.
Use feature-private lock/storage doubles for permitted local logic; never enable the production scheduler.

Time before due yields no work; source/lock unavailable is deferral within the window, never authoritative zero.
No new effect attempt is admitted at/after cutoff; admission is recorded after blocking locks and immediately before effect writes. At cutoff cancel work and reconcile already-started transactions. A real late commit from an already-admitted transaction is retained; no replacement after cutoff and no fabricated commit timestamp. The central digest-only admission/recovery helper does not relax ADR-0014, Reminder or email deadlines. Existing digest schema lacks explicit fields for all conceptual
run-generation/request/expiry evidence; persistent mapping/additive schema review is a selective blocker, not
permission to put opaque state in scan_position or edit frozen migrations. Do not claim fencing from memory.

### B04 — reviewed count/directory clients

ADR0015 independent architecture/Auth acceptance and Auth directory/Problem queue/count/native/security review
must precede approved-set promotion/generation and adapters. Current public Auth lookup is not that directory.
Use only pinned scoped digest-directory/digest-counts generation after actual approval; central coordinates
actual proto/pkg paths. Clients implement the existing internal ports; servers remain Auth/M1-07/M1-08-owned.

Native UUID/int64/Timestamp, certificate-verified method-scoped Notification identity,2s/call,3calls/5s operation,
daily cutoff and finite page/batch budgets. Stable request/snapshot/page bindings recover lost responses. No
names/emails. Zero counts differ from unavailable; expired/incomplete/mixed snapshots or unknown queue/eligible
population fail closed, never silently replace a frozen set. Active nonsuspended Moderator/Admin and Pending+
claimed-undecided definitions still need actual owners. No network/RPC during per-recipient effect transaction.

### B05 — frozen evidence and restartable count-only fanout

Persist/recover first successful Problem count snapshot with exact browser-safe counts. Both0 closes the date
without effects. Nonzero requires frozen successful count evidence and COMPLETE same-generation Auth recipient
snapshot before fanout. Partial directory is not complete, outage not0, expired snapshot not a new population.
Durable request/expiry/run identity depends on the central mapping above; internal doubles prove logic only.

For each frozen recipient, use one owning transaction: validate daily/run/lock/cutoff evidence; lock recipient
state in the reviewed order; insert unique daily recipient, matching inbox origin/target/count/date; increment
recipient version once and commit recipient status together. No fabricated Kafka event/effect receipt for local
digest jobs, no network in this transaction. Preserve schema2 digest target FK and recover stable inbox IDs.
Dedup/uniqueness remain necessary despite advisory locking.

Lost COMMIT reply stays recovering until primary/in-flight transaction outcome is resolved/fenced. After cutoff,
recover already committed rows only, never create missing effects or retry history. An already-admitted late commit from the cancellation race is an actual effect to retain, not a deletion/reissue opportunity. Exclusive admission, generation/lock fencing and authoritative recovery require actual owning evidence before acceptance or activation; no physical commit deadline is claimed for daily digests.

## Risks / Trade-offs

Remote queue/recipient/snapshot definitions remain unapproved → gate B04/real digest only; continue moderation
facts and internal logic. Existing schema/helpers do not themselves prove run fence/cutoff → retain explicit
progress blockers. Foundation fixture selectors do not run new feature SQL automatically → central registration
and actual non-skipped tests are required; mocks are not SQL, mTLS, producer or managed readiness.

## Migration Plan and lifecycle

No runtime migration is performed by this proposal. Reuse frozen Notification Goose00001/00002 and expected
schema2; any later additive SQL version is centrally allocated/reviewed, never runtime DDL, cross-service SQL
or a member-renumbered migration. Keep composition/routes/workers disabled; central integration owns eventual
wiring. Rollback disables feature code without deleting receipts/history or automatically running Goose Down.

Follow [Team Workflow](../../../docs/process/workflow.md): assignment in the linked GitHub Issue; Gate1 on the
actual child draft PR with proposal/contract scope; same child PR for Apply and independent cross-tool/human
Gate2. Technical guidance lives here, task definitions/verification in tasks.md, session progress/blockers in
progress.md. The previously approved central ledger/task-receipt checks remain existing evidence mechanisms,
not substitutes for issue assignment, PR review or permission. Do not add another packet/bootstrap/approval
framework, copy personal prompts into architecture docs or maintain a second child progress record.

Normal branching is feature/<change-id> from develop with one accountable owner. The Orchestrator-approved
**DEV-READY exception** allows only limited isolated local work from
ba3a36e152b8cfcfe0026142f94ea280f544c0fb (implementation ancestor b058120a8845833122b91b5f9778e4873cd7ba8a),
before Foundation merge/archive/F-READY. It still needs this child's independent exact-head Gate1 and explicit
bounded Apply. It does NOT approve a different Gate1 diff standard: a branch inheriting unmerged Foundation
runtime has a non-proposal develop diff. That unresolved review/branch integration boundary must be recorded
and resolved under the established workflow, not hidden by a baseline-relative packet review. Do not copy a
current whole ledger or R10 runtime into a child to manufacture readiness. F-READY remains unpublished.

No per-task approval is needed for ordinary continuation inside an actually approved scope. At a blocked
criterion, leave the task unchecked, update the single child progress.md, and continue another authorized
independent task. Actual native-owner/resource gates remain selective. No merge, staging, archive, deployment,
activation, Azure or bypass is authorized. GOV-01 is the previously approved M1-10 timing policy, not a staging
or archive waiver; Foundation's own lifecycle and later F-READY publication remain genuine separate gates.

Doc impact: update this child's existing proposal/design/tasks/progress and owned feature documentation as
implementation occurs. Final Integration owns shared router/gateway/frontend-shell and final API publication;
accepted ADRs/event contracts, product/delivery plan, workflow and canonical specs are not rewritten here.

## Focused central persistence candidate (not member Apply authorization)

Candidate SQL is [contracts/00003_digest_coordination.sql](contracts/00003_digest_coordination.sql), outside
active migrations. Central helpers are `postgres/{conflict_candidate,digest_candidate}.go`, unwired and subject
to focused event-owner/Notification review and new owning SQL evidence. Frozen00001/00002, schema2 version,
member contract pins and Foundation F08/F09 are unchanged. Eight changes/52 IDs remain; B01 completion and
actual child progress remain on PR100. Do not copy this branch's inherited old child progress over member work.

BatchStore bridge for Member3 review before implementation:

- `RunLock.TryAcquire` delegates to `AcquireDigestSession`; lease Lost uses session.Done; Release closes/joins
  the dedicated connection. Carry Binding's date/generation/run UUID in the feature-private Run, not frozen DTOs.
- Before the initial counts/directory call, `PrepareRequest` commits the stable daily request UUID. Before
  EVERY RPC, `ReserveCall` commits its retry reservation and supplies the effective deadline. Error/uncertain
  reservation means no I/O; restart reuses request/cursor and counters, even if a reserved call never ran.
- Load maps `LoadEvidence` into BatchEvidence. Add observed-at to feature-private evidence or pass it separately
  from the approved RPC adapter; do not synthesize it from the clock. FreezeCounts/FreezeDirectory delegate to
  `FreezeEvidence` only after complete source/page validation. No frozen shared port changes are needed.
- CommitRecipient delegates to the central helper with an owning `DigestInboxWriter` that only inserts the
  typed inbox row; central owns daily uniqueness, admission, recipient lock and version increment. The member
  must not increment version twice. Zero counts close without directory; complete empty directory emits none.
- **Replace feature-private RecipientCommit.CommittedAt with actual existence plus ObservedAt.** Never fill a
  commit timestamp from admission/created/observation time. Before cutoff, ResolveRecipient uses the live session;
  after cutoff or session loss, Close first then ResolveDigestRecipient on the primary. Busy/timeout remains
  unresolved; recovery cannot insert. This is the concrete B03/B05 interface change requiring Member3 review.
- B02 may wrap existing Store with ConflictHoldingStore only after owner review. Every error remains unresolved;
  persist diagnostic incident separately and never call Frontier.Durable for it. No new disposition enum.

Candidate tests are separate central SQL/unit tests. The three B06 feature SQL groups remain Member3-owned;
register real source only. PostgreSQL request: one existing-supervisor container/1CPU/512MiB/tmpfs/300s including
cleanup, source-pinned after focused review, no retries/remote/Azure. This is a NEW request, not either authorized
Foundation run. Kafka request is separately gated: propose one broker/1CPU/1GiB/tmpfs, 300s including cleanup,
one source-pinned offset/rebalance run with no retry; confirm compatibility with the existing broker fixture
before authorization/execution. No broker deployment or resource window is implied by this proposal.

After focused approval AND a fresh explicit resource window (not now), the existing guarded command is:
`NOTIFICATION_FIXTURE_ALLOW=1 NOTIFICATION_RESOURCE_AUTH_REF=<new-real-reference> GOTOOLCHAIN=go1.25.8 make test-notification-db SLICE=coordination-candidate`.
The constraint tests apply candidate SQL in rollback transactions; the actual-helper bundle commits the overlay
and least-privilege grants only in the supervisor-owned disposable database. Goose remains2; this is not
schema2 startup/catalog acceptance, promotion, staging or F-READY evidence. Three constraint functions plus TestCoordinationCandidateHelpersSQL (real committed helper subtests) run, not Member3
feature acceptance or the already accepted R09/managed suites. Independent cleanup remains mandatory.

## Focused corrections after independent ab3ea272 review

1. **Position serialization:** incident/disposition triggers and ConflictHoldingStore acquire the same durable
   position row through notification_lock_position. Its write/row lock survives the rejected effect savepoint
   rollback; incident decision and COMMIT remain inside the outer transaction. Triggers also take the gate,
   so direct SQL races serialize. READ COMMITTED sees the winner after the lock; stale repeatable/serializable
   snapshots fail serialization rather than deciding from an old existence check. Existing accepted facts and
   effects never change. A disposition committed before a later reviewed replay cannot be retroactively
   unacknowledged; that historical record is retained and the conflicting current replay returns ErrConflict.
2. **Controlled decoder recovery:** stop/fence the affected consumer generation under separately authorized
   maintenance. Event-owner and Notification reviewers verify the exact original raw hash/position, original
   accepted source/event identity and the corrected canonical known digest under the exact reviewed decoder
   artifact. A genuine different known fact cannot qualify. A separately authorized migration/operator identity
   may append event_conflict_recoveries with those bindings and the actual review reference; runtime cannot
   insert/update/delete it. An approved replay must pin the same decoder SHA256 in trusted composition
   (DecoderRevision; zero defaults to no recovery), reproduce the original accepted fact and raw hash, and
   acquire the position lock. Only that full fact path may write completed; RecordDisposition remains denied
   for held records. Source deployment alone, a review URL alone or the attestation alone grants no skip.
   Keep the incident and original effects immutable. No operator action or production repair is authorized by
   this candidate; no actual recovery attestation is supplied. SQL tests use explicitly synthetic attestations.
3. **Frozen population:** FreezeEvidence inserts members and seals the directory in one batch/evidence-locked
   transaction. A deferred constraint rejects a committed unsealed snapshot; member INSERT locks those same
   rows and rejects a sealed population. UPDATE/DELETE remain forbidden. The explicit candidate
   [runtime grants](contracts/coordination-runtime-grants.sql) allow only necessary columns/DML; no direct
   guard-table writes, recovery attestations, member mutation or runtime DDL. Load/fanout require sealed data.
4. **Actual helpers:** TestCoordinationCandidateHelpersSQL uses committed requests/reservations and a second
   connection, restarts owners, checks database generation fencing, rejects append/unseal, exercises real
   recipient rollback/missing inbox/double version/concurrent duplicate effects and reconciles on the primary.
   It also proves actual lock waiting and reviewed-decoder recovery vs genuine identity conflict. The
   package-private timing seam controls only fixture calendar time; the exported production constructor always
   uses database clock_timestamp and the real deadline context, with no environment/configuration bypass.
   These tests prove owning transaction behavior when run, not physical SMTP/ADR0014 deadlines or remote servers.

**One consolidated candidate SQL verification request (not authorization):** after focused source review,
explicit M0-14 host release, capacity check and coordinated lock availability, authorize exactly one invocation
of the existing command above at the final reviewed source/hash. One PostgreSQL15.6 container,1CPU,512MiB,
tmpfs-only data, no host volume/remote DB/Azure; maximum300s including independently verified cleanup;
no automatic retry or limit increase. The same supervisor compiles the owning race-test binary, runs the
three constraint tests plus the actual-helper bundle, records SQL/grant hashes and verifies cleanup even on
failure. Capture source SHA, observed limits, elapsed time, per-test output and cleanup separately. No Kafka,
image build, original R09/managed rerun, migration promotion or service activation is included. Existing
Foundation resource authorizations remain distinct and unchanged. Member B06 feature SQL groups still await
actual member source; this request is central candidate verification only.

## Source preflight: custom setting is not recovery authority

At the authorized6833a3dc source, the disposition guard trusts a user-settable custom GUC after an operator
attestation exists. An ordinary runtime session can read the approved digest, set that value and attempt a
completed disposition without using the reviewed fact path. This is a concrete source-level bypass, not a
reported SQL execution result. The exact6833a3dc authorization remains unconsumed; it does not cover this patch.

The supplemental correction requires authenticated session_user membership in the attestation table's owning
migration group, in both the wrapper and database trigger, in addition to all existing pin/raw/fact/review
bindings. It reuses the existing owner-vs-runtime identity boundary; no new role, grant, service or workflow.
Runtime may not assume that owner group under Foundation's least-privilege checks. Setting a custom value
cannot change authenticated identity or owner membership. Normal workers remain held; reviewed repair uses
an explicitly authorized owning maintenance identity with pinned decoder and immutable attestation. This
neither authorizes such maintenance nor gives normal application composition owner credentials.

The actual-helper test explicitly sets the matching custom value and attempts a direct completed INSERT as
the ordinary runtime role, requiring rejection. It separately rejects the normal wrapper even with the right
pin and verifies the positive repair only through the owning fixture identity. Synthetic attestations remain
fixture-only. No SQL fixture was run; new source-specific acceptance/authorization is required before testing
this supplemental patch. Foundation PR95, its two existing authorizations and the accepted6833a3dc tree stay
unchanged. The M0-14 host hold is still active until an explicit release is supplied.

## Actual candidate run1 — setup failure, no retry

The authorized900f770f run failed in27.427594s during baseline Goose migration TCP connection establishment,
before candidate DDL or any candidate test. Limits1CPU/512MiB/tmpfs were observed; container absence and lock
release were independently verified. See [failed receipt](../../../docs/architecture/notification/evidence/add-notifications-core/candidate-sql-run-1-failed.json).
No identity, population, fencing or GUC SQL acceptance is claimed. Original server logs were unavailable after
cleanup, so the exact failure cause is unproved. The old Unix-socket pg_isready can accept the official image's
temporary initialization server before the final TCP listener starts, consistent with the observed reset.

The minimal harness correction requires loopback TCP readiness before createdb/Goose and captures bounded,
sanitized owned-container failure logs/state before removal when remaining WORK budget permits. It never
spends cleanup reserve on optional diagnostics, changes no resource limits, restarts no container and adds
no fixture retry/runner. Synthetic regression checks TCP target, failure diagnostics and cleanup ownership.
Foundation's completed source-specific acceptance and currentf437e1b6 Gate2 checkpoint stay unchanged.
The failed candidate authorization is consumed; a fresh exact-source authorization is needed to run again.


### Candidate run2 — artifact-loader correction

Sourcee7d9184b passed final TCP readiness and baseline schema2 migration, but the first SQL test could not
open its package-relative candidate SQL path when the supervisor ran the compiled binary from repository
root. The single authorized invocation failed in13.888198s with independent cleanup and no retry; see
[run2 receipt](../../../docs/architecture/notification/evidence/add-notifications-core/candidate-sql-run-2-failed.json).
Candidate SQL assertions did not execute. The test-only reader now resolves both SQL and grants from the
compiled test source location and is shared by constraint/helper tests. A no-DB regression changes cwd to an
unrelated temporary directory and reads both artifacts. SQL/grants, supervisor limits and active schema2
remain unchanged. A fresh source-pinned authorization is required before another SQL invocation.


### Verified central persistence handoff — sourceac49e47d

[Actual candidate SQL receipt](../../../docs/architecture/notification/evidence/add-notifications-core/candidate-sql-run-3.json):
one authorized run passed4 groups including5 committed-helper subgroups in23.792391s with independent cleanup.
Frozen00001/00002 and active schema2 remain unchanged. This resolves central SQL evidence, not promotion
or member feature acceptance. The earlier failed receipts remain historical evidence; no automatic retry.

Concrete Member3 source mapping against PR100 cfb49b1: RunLock/BatchStore currently exist, but
RecipientCommit.CommittedAt/ErrLateCommit and strict late-commit validation still implement the superseded
digest-only policy. Member3 owns replacing that private result with TargetID/Exists/ObservedAt and retaining
real already-admitted late commits. ObservedAt is primary observation, never a fabricated commit timestamp.
Central DigestRequestID/DigestTargetID preserve the existing moderator_daily UUID derivation exactly.

The feature-private source-evidence boundary must retain the actual native observed_at: return counts plus
ObservedAt from a private adapter/reader and add ObservedAt to the feature-private DirectorySnapshot. The
frozen shared CountsSnapshot/ReviewCountsReader DTOs remain unchanged; do not hide the missing value in
DueAt, a cache keyed by arbitrary fields or local clock time. Map those private values into DigestEvidence.
PrepareRequest and ReserveCall must complete durably before every external call; uncertain reservation
starts no RPC, and restart reuses the same source/page identities and consumed budgets. BatchStore bridges
only these private ports to the separately reviewed central helpers. The owning InboxWriter inserts one
typed row only; the central transaction owns recipient uniqueness/lock/version increment.

Member3 may refine authorized internal logic/doubles against this mapping now. Actual SQL adapter wiring
requires focused mapping agreement, migration-promotion and Apply authorization; central does not implement
member feature files. Native contract/client promotion and external server/security acceptance are separate.
