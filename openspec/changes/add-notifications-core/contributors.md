# Contributor execution plan and task cards

This is a proposed distribution plan, not an assignment to named people. Read [proposal](proposal.md),
[design](design.md), [persistence/ports](persistence.md), [contracts](contracts/README.md),
[requirements/dependencies/tests](verification.md) and [decisions](decisions.md). Permanent authorities are
[canonical notification](../../../openspec/specs/notification/spec.md),
[canonical realtime](../../../openspec/specs/realtime-updates/spec.md),
[ADR-0005](../../../docs/architecture/adr/0005-api-and-event-conventions.md),
[ADR-0007](../../../docs/architecture/adr/0007-service-boundaries-and-data-ownership.md),
[ADR-0009](../../../docs/architecture/adr/0009-email-delivery.md),
[ADR-0014](../../../docs/architecture/adr/0014-contest-reminder-authorization.md), and the permanent
[event registry/catalog/handoffs](../../../docs/architecture/contracts/events/README.md).
A contributor needs these documents, not earlier conversations. Contracts here are drafts awaiting review.

## Foundation Ready

T01 → T02 → T03 produces a reviewed, merged, exact commit **F-READY**. All of these must pass:

1. Go 1.25.8 module/layers compile; schema-version checks run before workers; all effects default disabled.
2. Reviewed owning schema passes real isolated SQL uniqueness/FK/atomicity tests and restricted-runtime-role tests;
   migrations are official Goose, with one centrally allocated sequence, no runtime DDL.
3. Native ports, common enums/errors/identity types and REST/schema conformance manifest are frozen. Raw int64,
   source/topic/key/size/optional/unsupported cases match the permanent reference suite.
4. Reusable deterministic RPC/SMTP/broker/clock/fence/transaction doubles cover all member inputs/failure states;
   each proposed package has an executable unit-test entrypoint, no cloud/broker/database needed for ordinary unit work.
5. Gateway trust/session/role and error-envelope tests pass; no unprotected direct listener or accidental worker start.
6. One owner publishes F-READY SHA, API/proto schema hashes and commands/results. Shared file ownership is recorded.

F-READY does not claim any remote server exists. Auth/Problem/Contest native/security owner reviews are extra
contract-freeze gates for the affected B/D/E clients; A/C can proceed on their independent approved contracts.
M2-01 server completion is never a global F-READY prerequisite. No SQL/fixture is run during this Propose session.

## Dependency DAG and waves

```mermaid
flowchart TD
 T01 --> T02 --> T03
 T03 --> T04 --> T11
 T03 --> T05 --> T06
 T03 --> T07
 T03 --> T08
 T03 --> T09
 T03 --> T10
 T04 --> T12
 T06 --> T12
 T07 --> T12
 T08 --> T12
 T09 --> T12
 T10 --> T12
 T11 --> T12
 T12 --> T13 --> T14
```

T09/T10 run in parallel against frozen DeliveryStore/InAppExecutor/ReminderAuthority doubles; neither imports
unfinished feature implementations. Actual SMTP integration requires T08; cross-feature assembly waits at T12.
T11 can build an injected stream adapter after T04, then central integration connects the T07 implementation.
External contract/security approvals gate affected work; external live servers gate joint acceptance, not ordinary
unit work. All real fixtures require separately approved resource windows.

| Wave | Work | Exit / critical path |
|---|---|---|
| 0 | Gate 1 design/decomposition/contract decisions | No Apply until approved and child changes scoped |
| 1 | T01, then T02, then T03 | F-READY and owning API/DB tests |
| 2 | A:T04→T11; B:T05→T06; C:T07; D:T09; E:T10; Auth:T08 | Independent vertical slices, exact commits against stable interfaces |
| 3 | T12 centrally | Generated code, private Auth server, gateway/shell/config wiring; all feature branches integrated |
| 4 | T13→T14 | Owned-stack recovery/security/two-replica evidence, external gate ledger, review/CI |
| External | M1-07/M1-08/M1-13/M2-01 and platform readiness | Actual producer/server/joint evidence before corresponding activation |

Likely critical path: foundation → D/E delivery/protocol proof → central assembly → recovery/security acceptance.
SMTP extraction can overlap wave 2. Capacity/security/remote servers may extend activation beyond code completion.

## Ownership and effort

| Role | Packages | Owned files | Shared files excluded | Relative effort / risk |
|---|---|---|---|---|
| Foundation owner | T01–T03 | shared service schema/types/ports/testkit | no member feature handlers | ~3 expert days; schema/interface review risk |
| Member A | T04,T11 | inbox use cases/handlers/repos; new website notification module/page/tests | Header/AppShell/AuthProvider, router and migrations | ~3–4 days; medium, SQL concurrency and auth |
| Member B | T05,T06 | moderation/digest vertical slices and count/directory clients | Auth/Problem servers, common consumer, migrations | ~3–4 days; medium/high, frozen snapshots and source readiness |
| Member C | T07 | stream/ticket/revision adapters, realtime use cases/handlers | existing Submission SSE, gateway/shell wiring | ~2–3 days; medium/high, replicas/resources/revocation |
| Member D | T09 | email state, controller, mail/resolver adapters and delivery repo | shared transport/Auth templates, shared ports/SQL | ~4 expert days; high, physical fencing/uncertainty |
| Member E | T10 | reminder client/coordinator/alias and in-app authorization adapter | Contest server, D controller implementation, A public API | ~4 expert days; high, distributed evidence and exclusive commit cutoff |
| Auth/shared owner | T08 | generic transport and Auth adapter regression | Notification business policy and other Auth use cases | ~2 days; high regression sensitivity, separate refactor |
| Integration/acceptance owner | T12–T14 | wiring/generated/server/router/config/shell/evidence/doc hotspots | no unreviewed contract/ADR/product edits | ~3–4 days plus external gates |

Estimates assume experienced contributors, reviewed contracts and authorized fixtures; they are not commitments.
D/E carry more correctness risk; reserve pairing/review time rather than assigning unrelated UI work to equalize
line counts. If a child exceeds four days or 15 session-sized tasks, split it again before its Gate 1. Five
member streams are recommended; central foundation/Auth/integration roles can be scheduled separately by the
Orchestrator, without naming or assigning actual members here.

## Git and task accounting

The Orchestrator confirmed **recommend seven single-owner functional changes**, execution topology to be
approved at Gate 1. This packet currently contains 14 milestone work packages; it is too large for ordinary
one-owner/1–4 day Apply. It must NOT be implemented wholesale from this branch.

| Proposed change / branch | Program cards | Exclusive delta ownership after approved repartition |
|---|---|---|
| add-notifications-core (narrow to foundation) | T01–T03 | Pure foundation/scaffolding, no new user behavior: evaluate explicit skip_specs at repartition, not an invented delta |
| add-notification-inbox | T04,T11 | NC-02 |
| add-moderation-notifications | T05,T06 | NC-03/04 |
| add-notification-realtime | T07 | NTF-RT01/02/03 |
| add-notification-email-delivery | T09 | NC-05/07 |
| add-contest-reminder-client | T10 | NC-08 |
| integrate-notifications-core | T12–T14 | NC-01/06/09 whole-stack acceptance |

Additionally, workflow §4 requires refactors to be separate: propose `extract-shared-smtp-transport` for T08 as
an Auth-owned prerequisite, with behavior-preserving Auth regression, explicitly reviewed skip_specs if no
behavior changes. It is not silently inserted into the delivery plan or authorized here. Seven functional
changes plus this ancillary refactor means eight implementation PRs if this decomposition is approved.

Each child will contain 5–15 **session-sized** tasks (suggested split below), one owner, its own tasks/progress,
normal independent Gate 1/Gate 2 and CI. Before Apply, the program owner must repartition this packet's delta
requirements exactly once into those approved changes, narrow root scope/tasks and retain program references.
No overlapping duplicate requirements or direct canonical edits. This is a proposed next step, not done now.
All five member branches begin from develop after F-READY merges and target develop; contracts/feature flags
permit independent merges. Freshly fetch before branching/PR; never modify another member's worktree, reset or
force-push. Feature branches use `feature/<approved-child-change-id>`.

Suggested child task boundaries (stable program card remains the traceability parent):

- Foundation: T01a module/layout; T01b reviewed SQL; T01c migration/startup tests; T02a ports/auth/errors;
  T02b exact event decoder/disposition; T03a fixtures; T03b freeze/disabled smoke.
- Inbox: T04a repo snapshot/count; T04b auth/HTTP; T04c concurrency; T11a UI/API module; T11b navigation/privacy;
  T11c UI regression/evidence.
- Moderation/digest: T05a typed mapping; T05b atomic effects/replay; T06a count/directory clients;
  T06b daily snapshot/batch; T06c restart/cutoff tests; T06d owner handoff evidence.
- Realtime: T07a tickets/trust; T07b snapshot/version poller; T07c SSE lifecycle; T07d replica/slow-client tests;
  T07e contract/security evidence.
- Transport refactor: T08a protocol port; T08b bounded connection/cancel; T08c DATA classification;
  T08d Auth adapter preservation; T08e transcript/regression evidence.
- Email: T09a claims/store/outcomes; T09b Auth resolver; T09c controller/launch fencing;
  T09d retry/restart/uncertainty; T09e local SMTP fault evidence; T09f privacy/limit gates.
- Reminder: T10a immutable bindings; T10b authorize/resolve/report client; T10c logical alias/channel coordinator;
  T10d local in-app recovery/cutoff; T10e R01/R02/race suite; T10f M2-01 handoff.
- Integration: T12a Auth private server/security; T12b generated/native wiring; T12c gateway/config/Goose registration;
  T12d website shell/stream glue; T13a owned-stack recovery; T13b measured privacy/isolation/deadlines;
  T14a permanent docs/gates; T14b final review/CI.

Single integration branch alternative: member task PRs target a protected M1-10 branch; one change owner updates
its tasks/progress after exact-head review, then one final PR targets develop. Advantage: one assembly checkpoint;
costs: long-lived divergence, serial hotspot conflict, stale approvals and a multi-contributor/size/topology
exception to the current workflow. **Not recommended by default, not approved.** No member PR should assume it.

Only each change owner updates its tasks/progress; members report evidence in PRs referencing card + child IDs.
The program owner updates the milestone ledger after accepted child results, not on claims of completion.
One integration owner allocates migration versions, proto/Wire generation, shared config and gateway/shell edits.
Contracts are versioned before feature branches start; breaking a frozen port requires a coordinated contract PR
and affected owners' review before dependent code. Never silently patch a member's interface or duplicate it.

## Common task-card rules

Every card below requires its named F-READY and external contract gates, and the sources linked above. It owns
only listed feature files; shared migrations, ports/entities/enums, `go.mod/go.sum`, generated code,
`container/providers.go`, routers, shared config, Compose/infra/CI and website shell are central hotspots unless
explicitly assigned in the card. Adding a file in another slice is also a scope change.

Non-goals for every member: no new event type/schema, cross-service SQL, Contest server, provider selection,
production recipients, named-member assignment, resources/deployment, accepted ADR/product/plan edits or managed
activation. Auth/Problem/Contest contracts or ordinary flags do not replace owner readiness evidence.

PR submission: target the approved child/develop topology, name card+leaf IDs and exact F-READY SHA, include
positive/negative/auth/concurrency tests and exact commands/results/skips, scenario references, doc impact,
external pending gates and rollback/flag behavior. No mark-complete before evidence. Cross-tool review and
independent human Gate 2 remain required under normal workflow. Do not claim fixture results as live acceptance.

Definition of done per card: deliverables and all listed tests pass on its exact head, scope/whitespace/links
are clean, interfaces stay frozen, meaningful unit/owning-DB integration evidence exists where required, CI and
independent review pass, and downstream limitations remain explicit. Commands below are **future commands after
foundation**, not evidence that these files or tests exist now. Full integration requires separate fixture approval.

If a contract/dependency is insufficient: stop only affected work, give the integration owner the failing example
and proposed compatibility impact; continue unrelated approved tests. Do not guess fields, weaken privacy,
implement another service's runtime or hide a failing test behind a mock.

## Task cards

### T01

**Establish Notification module and owning schema**

- **Objective / why:** Add reviewed schema with every uniqueness/FK/index from persistence.md, module/layout and disabled composition; no business workers started.
- **Requirements/contracts:** NC-01, NC-02, NC-05; ADR-0007/0011; read the common source pack and exact relevant draft.
- **Prerequisites:** Gate 1 and separate Apply authorization; F-READY is the output.

- **Role / wave:** Foundation owner; sequential foundation.

- **Owned files:** `services/notification/go.mod; internal/domain/entity/*; migrations/00001_initial_schema.sql; schema-version check`.
- **Shared files:** common exclusions above; request central/owning review for any edit.

- **Required behavior/deliverables:** Add reviewed schema with every uniqueness/FK/index from persistence.md, module/layout and disabled composition; no business workers started.
- **Positive, negative, authorization and concurrency tests:** Real isolated PostgreSQL: duplicate fact/effect/logical delivery/daily recipient; rollback atomicity; foreign FK; valid/up/down-on-empty and nonempty rollback refusal; runtime role cannot DDL; startup wrong-version stops.

- **Verification:** `(cd services/notification && GOTOOLCHAIN=go1.25.8 go test ./internal/domain/... ./internal/adapter/outbound/persistence/postgres/...)`. Include fixture opt-in/source identity and non-skipped results for SQL/broker/controller evidence.
- **External dependencies:** see [gate matrix](verification.md#cross-milestone-gates); remote/server/security evidence is not implied by doubles.
- **Done/evidence/PR/non-goals/gap handling:** common task-card rules apply; attach test names, commands, exact SHA, results and honest remaining gates before requesting completion.

### T02

**Freeze native ports, trust and event-consumer foundation**

- **Objective / why:** Implement bounded raw-envelope/selected-payload validator, receipt/transaction ports, shared auth/errors and consumer disposition infrastructure; no feature effects.
- **Requirements/contracts:** NC-01, NC-07, NC-09; ADR-0005/0007; permanent M1-06 fixtures; read the common source pack and exact relevant draft.
- **Prerequisites:** T01; F-READY is the output.

- **Role / wave:** Foundation owner; sequential foundation.

- **Owned files:** `services/notification/internal/application/port/*; internal/adapter/inbound/kafka/base*; internal/adapter/inbound/http/auth*; internal/domain/errors.go`.
- **Shared files:** common exclusions above; request central/owning review for any edit.

- **Required behavior/deliverables:** Implement bounded raw-envelope/selected-payload validator, receipt/transaction ports, shared auth/errors and consumer disposition infrastructure; no feature effects.
- **Positive, negative, authorization and concurrency tests:** Raw 65536/65537 bytes including whitespace/multibyte; exact int64 tokens; optional unknown fields; wrong source/topic/key; unsupported-first replay; DB error leaves offset; spoofed identity/unknown role fails; malformed input records sanitized metadata only.

- **Verification:** `(cd services/notification && GOTOOLCHAIN=go1.25.8 go test -race ./internal/adapter/inbound/... ./internal/application/port/...)`. Include fixture opt-in/source identity and non-skipped results for SQL/broker/controller evidence.
- **External dependencies:** see [gate matrix](verification.md#cross-milestone-gates); remote/server/security evidence is not implied by doubles.
- **Done/evidence/PR/non-goals/gap handling:** common task-card rules apply; attach test names, commands, exact SHA, results and honest remaining gates before requesting completion.

### T03

**Publish reviewed F-READY contracts and reusable test harness**

- **Objective / why:** Freeze REST/native ports, mock Auth/Problem/Contest scripts, clock/skew/fence and SMTP doubles, transaction barriers; publish exact F-READY commit and contract manifest; feature-disabled health smoke.
- **Requirements/contracts:** All NC/NTF-RT interfaces; ADR-0005/0009/0014; read the common source pack and exact relevant draft.
- **Prerequisites:** T02; F-READY is the output.

- **Role / wave:** Foundation owner; sequential foundation.

- **Owned files:** `services/notification/internal/testkit/*; internal/application/port/* only reviewed freeze edits; future contract index and test helpers`.
- **Shared files:** common exclusions above; request central/owning review for any edit.

- **Required behavior/deliverables:** Freeze REST/native ports, mock Auth/Problem/Contest scripts, clock/skew/fence and SMTP doubles, transaction barriers; publish exact F-READY commit and contract manifest; feature-disabled health smoke.
- **Positive, negative, authorization and concurrency tests:** Each planned member package compiles against frozen ports; test doubles cover grant/deferral/seal/lost response/channel mismatch; known raw-value corpus matches permanent reference suite; no background side effects under default flags.

- **Verification:** `(cd services/notification && GOTOOLCHAIN=go1.25.8 go test -race ./internal/testkit/... ./internal/application/port/...)`. Include fixture opt-in/source identity and non-skipped results for SQL/broker/controller evidence.
- **External dependencies:** see [gate matrix](verification.md#cross-milestone-gates); remote/server/security evidence is not implied by doubles.
- **Done/evidence/PR/non-goals/gap handling:** common task-card rules apply; attach test names, commands, exact SHA, results and honest remaining gates before requesting completion.

### T04

**Deliver own inbox, unread count and monotonic read API**

- **Objective / why:** Implement three documented REST use cases and owned repositories; coherent page/count/version and first-read idempotency with current role filtering.
- **Requirements/contracts:** NC-02; notification.openapi.yaml; NFR-S01/S02/R04; read the common source pack and exact relevant draft.
- **Prerequisites:** T03; F-READY required.

- **Role / wave:** Member A: inbox/UI; parallel after prerequisites; assembly at T12.

- **Owned files:** `services/notification/internal/application/usecase/inbox/*; inbound/http/handler/inbox/*; outbound/persistence/postgres/inbox*.go and recipient_state*.go`.
- **Shared files:** common exclusions above; request central/owning review for any edit.

- **Required behavior/deliverables:** Implement three documented REST use cases and owned repositories; coherent page/count/version and first-read idempotency with current role filtering.
- **Positive, negative, authorization and concurrency tests:** API-01..05/10; anonymous/foreign/staff ownership; malformed UUID/body/query; read/read and insert/read races; duplicate effects no unread drift; REPEATABLE READ count/version; empty inbox.

- **Verification:** `(cd services/notification && GOTOOLCHAIN=go1.25.8 go test -race ./internal/application/usecase/inbox/... ./internal/adapter/inbound/http/handler/inbox/... ./internal/adapter/outbound/persistence/postgres/...)`. Include fixture opt-in/source identity and non-skipped results for SQL/broker/controller evidence.
- **External dependencies:** see [gate matrix](verification.md#cross-milestone-gates); remote/server/security evidence is not implied by doubles.
- **Done/evidence/PR/non-goals/gap handling:** common task-card rules apply; attach test names, commands, exact SHA, results and honest remaining gates before requesting completion.

### T05

**Deliver author moderation and failed pre-check effects**

- **Objective / why:** Map only accepted outcomes to safe author notices, atomically persisting receipt/effect/inbox; preserve historical review/decision references.
- **Requirements/contracts:** NC-01, NC-03; permanent pre-check/moderation schemas; D04; read the common source pack and exact relevant draft.
- **Prerequisites:** T03; F-READY required.

- **Role / wave:** Member B: moderation/digest; parallel after prerequisites; assembly at T12.

- **Owned files:** `services/notification/internal/application/usecase/moderation/*; inbound/kafka/moderation*.go; outbound/persistence/postgres/moderation_effect*.go`.
- **Shared files:** common exclusions above; request central/owning review for any edit.

- **Required behavior/deliverables:** Map only accepted outcomes to safe author notices, atomically persisting receipt/effect/inbox; preserve historical review/decision references.
- **Positive, negative, authorization and concurrency tests:** Problem+Quiz approval/changes/rejection and failed pre-check; passed/system_error no notice; concurrent duplicate/version switch/replay and commit-offset gap; conflict quarantine; no comment/diagnostic/premium content anywhere.

- **Verification:** `(cd services/notification && GOTOOLCHAIN=go1.25.8 go test -race ./internal/application/usecase/moderation/... ./internal/adapter/inbound/kafka/...)`. Include fixture opt-in/source identity and non-skipped results for SQL/broker/controller evidence.
- **External dependencies:** see [gate matrix](verification.md#cross-milestone-gates); remote/server/security evidence is not implied by doubles.
- **Done/evidence/PR/non-goals/gap handling:** common task-card rules apply; attach test names, commands, exact SHA, results and honest remaining gates before requesting completion.

### T06

**Deliver daily authoritative moderator digest**

- **Objective / why:** Implement durable 09:00 local-date batch, frozen counts/directory pages and restartable unique recipient fanout; proposed exclusive 09:15 cutoff only after approval.
- **Requirements/contracts:** NC-04; D10-02/03; Auth directory and Problem count proto; read the common source pack and exact relevant draft.
- **Prerequisites:** T05; F-READY required.

- **Role / wave:** Member B: moderation/digest; parallel after prerequisites; assembly at T12.

- **Owned files:** `services/notification/internal/application/usecase/digest/*; outbound/problem/review_counts*.go; outbound/auth/digest_directory*.go; outbound/persistence/postgres/digest*.go`.
- **Shared files:** common exclusions above; request central/owning review for any edit.

- **Required behavior/deliverables:** Implement durable 09:00 local-date batch, frozen counts/directory pages and restartable unique recipient fanout; proposed exclusive 09:15 cutoff only after approval.
- **Positive, negative, authorization and concurrency tests:** Nonzero/zero counts; upstream unavailable vs zero; incomplete/expired directory; role eligibility; two schedulers; crash after partial fanout; midnight/UTC+7 date; 09:00/09:15 equality and no historical catch-up. Defaults remain gated until policy/contracts approved.

- **Verification:** `(cd services/notification && GOTOOLCHAIN=go1.25.8 go test -race ./internal/application/usecase/digest/... ./internal/adapter/outbound/problem/... ./internal/adapter/outbound/auth/...)`. Include fixture opt-in/source identity and non-skipped results for SQL/broker/controller evidence.
- **External dependencies:** see [gate matrix](verification.md#cross-milestone-gates); remote/server/security evidence is not implied by doubles.
- **Done/evidence/PR/non-goals/gap handling:** common task-card rules apply; attach test names, commands, exact SHA, results and honest remaining gates before requesting completion.

### T07

**Deliver owner-scoped realtime invalidation**

- **Objective / why:** Implement separate-purpose ticket and metadata SSE, latest-only coalescing, bounded per-active-user durable version polling and cleanup; preserve Submission behavior.
- **Requirements/contracts:** NTF-RT01..03; NFR-C04/P05; notification.openapi.yaml; read the common source pack and exact relevant draft.
- **Prerequisites:** T03; F-READY required.

- **Role / wave:** Member C: realtime; parallel after prerequisites; assembly at T12.

- **Owned files:** `services/notification/internal/application/usecase/realtime/*; inbound/http/handler/realtime/*; outbound/stream/*; outbound/persistence/postgres/revision*.go`.
- **Shared files:** common exclusions above; request central/owning review for any edit.

- **Required behavior/deliverables:** Implement separate-purpose ticket and metadata SSE, latest-only coalescing, bounded per-active-user durable version polling and cleanup; preserve Submission behavior.
- **Positive, negative, authorization and concurrency tests:** API-06..10; revoked/expired/wrong-purpose/foreign-origin tickets; flush/write failure/cancel; two replicas observe external commits; reconnect snapshot; slow client; no rollback notification; bounded DB/subscriber resources.

- **Verification:** `(cd services/notification && GOTOOLCHAIN=go1.25.8 go test -race ./internal/application/usecase/realtime/... ./internal/adapter/outbound/stream/... ./internal/adapter/inbound/http/handler/realtime/...)`. Include fixture opt-in/source identity and non-skipped results for SQL/broker/controller evidence.
- **External dependencies:** see [gate matrix](verification.md#cross-milestone-gates); remote/server/security evidence is not implied by doubles.
- **Done/evidence/PR/non-goals/gap handling:** common task-card rules apply; attach test names, commands, exact SHA, results and honest remaining gates before requesting completion.

### T08

**Extract generic SMTP transport with Auth regression evidence**

- **Objective / why:** Separate protocol mechanics from existing Auth templates/policy, classify DATA vs QUIT, implement minimum caller/socket deadlines and cancellation, preserve Auth public behavior. No Notification policy in shared pkg.
- **Requirements/contracts:** NC-06; Accepted ADR-0009; separate refactor workflow; read the common source pack and exact relevant draft.
- **Prerequisites:** T03; F-READY required.

- **Role / wave:** Auth/shared-transport owner (separate refactor); parallel after prerequisites; assembly at T12.

- **Owned files:** `pkg/mailtransport/*; services/auth/internal/adapter/outbound/mail/smtp_provider*.go only; Auth wiring by central owner`.
- **Shared files:** common exclusions above; request central/owning review for any edit.

- **Required behavior/deliverables:** Separate protocol mechanics from existing Auth templates/policy, classify DATA vs QUIT, implement minimum caller/socket deadlines and cancellation, preserve Auth public behavior. No Notification policy in shared pkg.
- **Positive, negative, authorization and concurrency tests:** Existing Auth verification/reset suites and link/template/TLS regression; local SMTP transcript tests for STARTTLS/cert/auth, accepted DATA+failed QUIT, dropped DATA reply, 4xx/5xx, cancellation/cleanup; no external email.

- **Verification:** `(cd pkg && GOTOOLCHAIN=go1.25.8 go test -race ./mailtransport/...); (cd services/auth && GOTOOLCHAIN=go1.25.8 go test -race ./internal/adapter/outbound/mail/... ./internal/application/usecase/auth/...)`. Include fixture opt-in/source identity and non-skipped results for SQL/broker/controller evidence.
- **External dependencies:** see [gate matrix](verification.md#cross-milestone-gates); remote/server/security evidence is not implied by doubles.
- **Done/evidence/PR/non-goals/gap handling:** common task-card rules apply; attach test names, commands, exact SHA, results and honest remaining gates before requesting completion.

### T09

**Deliver durable email state and fenced execution controller**

- **Objective / why:** Implement channel store/claims, durable outcome history, only-winner launch controller, Auth resolver client and retry budgets. Can use MailTransport double until T08 merges; actual SMTP acceptance requires T08.
- **Requirements/contracts:** NC-05/06/07/09; MailTransport and DeliveryStore ports; ADR-0009; read the common source pack and exact relevant draft.
- **Prerequisites:** T03; F-READY required.

- **Role / wave:** Member D: durable email; parallel after prerequisites; assembly at T12.

- **Owned files:** `services/notification/internal/application/usecase/delivery/*; outbound/mail/*; outbound/auth/email_recipient*.go; outbound/persistence/postgres/delivery*.go; cmd/smtp-attempt/*`.
- **Shared files:** common exclusions above; request central/owning review for any edit.

- **Required behavior/deliverables:** Implement channel store/claims, durable outcome history, only-winner launch controller, Auth resolver client and retry budgets. Can use MailTransport double until T08 merges; actual SMTP acceptance requires T08.
- **Positive, negative, authorization and concurrency tests:** Local SMTP outcomes, transient/permanent split, intent/acceptance crash windows, paused stale worker and expired lease, cleanup failure, restart INDETERMINATE no resend, address privacy, current recipient changes, quota/rate saturation. Controller authority belongs only to current fenced launch.

- **Verification:** `(cd services/notification && GOTOOLCHAIN=go1.25.8 go test -race ./internal/application/usecase/delivery/... ./internal/adapter/outbound/mail/... ./internal/adapter/outbound/persistence/postgres/...)`. Include fixture opt-in/source identity and non-skipped results for SQL/broker/controller evidence.
- **External dependencies:** see [gate matrix](verification.md#cross-milestone-gates); remote/server/security evidence is not implied by doubles.
- **Done/evidence/PR/non-goals/gap handling:** common task-card rules apply; attach test names, commands, exact SHA, results and honest remaining gates before requesting completion.

### T10

**Deliver Contest authorization client and independent reminder channels**

- **Objective / why:** Persist logical channel obligations/aliases and immutable attempts; implement typed Authorize/Resolve/Outcome client, primary in-app recovery and exclusive cutoff barrier; integrate frozen A/D ports via doubles first.
- **Requirements/contracts:** NC-01/08; Accepted ADR-0014; Contest proto; starting-soon schema; read the common source pack and exact relevant draft.
- **Prerequisites:** T03; F-READY required.

- **Role / wave:** Member E: reminders/protocol; parallel after prerequisites; assembly at T12.

- **Owned files:** `services/notification/internal/application/usecase/reminder/*; outbound/contest/*; inbound/kafka/reminder*.go; outbound/persistence/postgres/reminder*.go`.
- **Shared files:** common exclusions above; request central/owning review for any edit.

- **Required behavior/deliverables:** Persist logical channel obligations/aliases and immutable attempts; implement typed Authorize/Resolve/Outcome client, primary in-app recovery and exclusive cutoff barrier; integrate frozen A/D ports via doubles first.
- **Positive, negative, authorization and concurrency tests:** All ADR-0014 R01/R02 cases; old/new reschedule order; no replacement under uncertainty; deferral same-attempt advance; seal-vs-authorize; conflicting evidence; email/in_app mismatch; no grant/start extension; clock/lock/commit cutoffs and post-expiry read-only recovery. Real deadline proof remains activation gate.

- **Verification:** `(cd services/notification && GOTOOLCHAIN=go1.25.8 go test -race ./internal/application/usecase/reminder/... ./internal/adapter/outbound/contest/... ./internal/adapter/inbound/kafka/...)`. Include fixture opt-in/source identity and non-skipped results for SQL/broker/controller evidence.
- **External dependencies:** see [gate matrix](verification.md#cross-milestone-gates); remote/server/security evidence is not implied by doubles.
- **Done/evidence/PR/non-goals/gap handling:** common task-card rules apply; attach test names, commands, exact SHA, results and honest remaining gates before requesting completion.

### T11

**Deliver frontend inbox, unread badge and authorized detail navigation**

- **Objective / why:** Use existing API/AuthProvider, controlled templates and exact reference.subject; wire stream client behind an injected adapter until T07 is ready. No Header/AppShell changes in member PR.
- **Requirements/contracts:** NC-02/03; NTF-RT01/02; REST contract and Problem-owned detail handoff; read the common source pack and exact relevant draft.
- **Prerequisites:** T04; F-READY required.

- **Role / wave:** Member A: inbox/UI; parallel after prerequisites; assembly at T12.

- **Owned files:** `website/src/features/notifications/*; website/tests/notifications-*.test.*; website/src/app/notifications/page.tsx only`.
- **Shared files:** common exclusions above; request central/owning review for any edit.

- **Required behavior/deliverables:** Use existing API/AuthProvider, controlled templates and exact reference.subject; wire stream client behind an injected adapter until T07 is ready. No Header/AppShell changes in member PR.
- **Positive, negative, authorization and concurrency tests:** Own/loading/empty/unavailable/error states, logout/user-switch clears private cache and stream, coherent badge, repeated read, paging inserts, reconnect invalidation, expired session, malformed/non-JSON gateway response, foreign detail denial, Problem unavailable, no premium text/comment cache or unsafe HTML. Actual detail link waits for M1-07 contract.

- **Verification:** `(cd website && npm run typecheck && npm test -- notifications)`. Include fixture opt-in/source identity and non-skipped results for SQL/broker/controller evidence.
- **External dependencies:** see [gate matrix](verification.md#cross-milestone-gates); remote/server/security evidence is not implied by doubles.
- **Done/evidence/PR/non-goals/gap handling:** common task-card rules apply; attach test names, commands, exact SHA, results and honest remaining gates before requesting completion.

### T12

**Integrate reviewed private servers, gateway, configuration and shared wiring**

- **Objective / why:** Land coordinated Auth private servers and generated/native contracts, route parity, feature wiring and service config/Goose/module checks. External Problem/Contest servers stay owned outside M1-10. Publish flags disabled and trustworthy listener/security prerequisites.
- **Requirements/contracts:** NC-07/09; all private/REST drafts; ADR-0005/0007/0011; owner gates; read the common source pack and exact relevant draft.
- **Prerequisites:** T04, T06, T07, T08, T09, T10, T11; F-READY required.

- **Role / wave:** Central integration owner with Auth/platform review; sequential central integration.

- **Owned files:** `services/notification/internal/container/*; cmd/server/*; shared config; proto/ and generated pkg/pb/; Auth private recipient/directory adapters; envoy/*; website Header/AppShell; Compose/migration runner/verify+CI registration`.
- **Shared files:** common exclusions above; request central/owning review for any edit.

- **Required behavior/deliverables:** Land coordinated Auth private servers and generated/native contracts, route parity, feature wiring and service config/Goose/module checks. External Problem/Contest servers stay owned outside M1-10. Publish flags disabled and trustworthy listener/security prerequisites.
- **Positive, negative, authorization and concurrency tests:** Private method mTLS/service authorization, missing/ineligible account indistinguishability, directory snapshot pages/retry, gateway spoofed headers and untrusted direct-listener denial; router parity, generated diff reproducibility, schema-startup and disabled-worker config tests; no credentials in examples.

- **Verification:** `GOTOOLCHAIN=go1.25.8 make test-quick; GOTOOLCHAIN=go1.25.8 make test; run reviewed protobuf/router/config checks`. Include fixture opt-in/source identity and non-skipped results for SQL/broker/controller evidence.
- **External dependencies:** see [gate matrix](verification.md#cross-milestone-gates); remote/server/security evidence is not implied by doubles.
- **Done/evidence/PR/non-goals/gap handling:** common task-card rules apply; attach test names, commands, exact SHA, results and honest remaining gates before requesting completion.

### T13

**Verify owned-stack recovery and publish external acceptance gates**

- **Objective / why:** Run real authorized local owning-DB/Kafka/Auth/SMTP and two-replica Notification tests, record each scenario and remaining Problem/Contest managed gate separately; never infer unavailable external readiness from mocks.
- **Requirements/contracts:** All 37 delta scenarios; NFR-D09/R04/P05/C04/A04; dependency matrix; read the common source pack and exact relevant draft.
- **Prerequisites:** T12; F-READY required.

- **Role / wave:** Central acceptance owner plus feature owners; sequential central integration.

- **Owned files:** `services/notification integration tests/test fixtures; owning evidence directory; shared test registration through integration owner`.
- **Shared files:** common exclusions above; request central/owning review for any edit.

- **Required behavior/deliverables:** Run real authorized local owning-DB/Kafka/Auth/SMTP and two-replica Notification tests, record each scenario and remaining Problem/Contest managed gate separately; never infer unavailable external readiness from mocks.
- **Positive, negative, authorization and concurrency tests:** Transactional dedup/concurrency/replay, commit-offset gap, crash/outcome windows, all accepted deadline/fence/channel cases, Auth regression, 2-replica p95<=10s, failure isolation and sanitized observability. External unavailable cases remain explicitly pending and feature gated.

- **Verification:** `Reviewed isolated fixture command after resource approval; GOTOOLCHAIN=go1.25.8 make test; npm --prefix docs/architecture/contracts/events/checks test`. Include fixture opt-in/source identity and non-skipped results for SQL/broker/controller evidence.
- **External dependencies:** see [gate matrix](verification.md#cross-milestone-gates); remote/server/security evidence is not implied by doubles.
- **Done/evidence/PR/non-goals/gap handling:** common task-card rules apply; attach test names, commands, exact SHA, results and honest remaining gates before requesting completion.

### T14

**Publish contracts, runbooks and Gate 2 readiness ledger**

- **Objective / why:** Publish permanent approved contracts/ports, migration/retention/replay/recovery/managed-disabled runbooks and evidence; reconcile all task/child acceptance without editing accepted ADR/product/delivery plan.
- **Requirements/contracts:** NC-09; workflow Gates1/2; all accepted owner handoffs; read the common source pack and exact relevant draft.
- **Prerequisites:** T13; F-READY required.

- **Role / wave:** Central change owner; sequential central integration.

- **Owned files:** `docs/architecture/contracts index; codebase docs; owning service README/runbooks; each approved change tasks/progress only by its owner`.
- **Shared files:** common exclusions above; request central/owning review for any edit.

- **Required behavior/deliverables:** Publish permanent approved contracts/ports, migration/retention/replay/recovery/managed-disabled runbooks and evidence; reconcile all task/child acceptance without editing accepted ADR/product/delivery plan.
- **Positive, negative, authorization and concurrency tests:** Links/anchors, strict all OpenSpec, permanent 206 suite, changed-file/secret/whitespace checks, exact-head hosted CI, independent cross-tool and human Gate2 review; no self-approval or enabled managed mail without owners.

- **Verification:** `openspec validate --all --strict --no-interactive; GOTOOLCHAIN=go1.25.8 make test; git diff --check`. Include fixture opt-in/source identity and non-skipped results for SQL/broker/controller evidence.
- **External dependencies:** see [gate matrix](verification.md#cross-milestone-gates); remote/server/security evidence is not implied by doubles.
- **Done/evidence/PR/non-goals/gap handling:** common task-card rules apply; attach test names, commands, exact SHA, results and honest remaining gates before requesting completion.
