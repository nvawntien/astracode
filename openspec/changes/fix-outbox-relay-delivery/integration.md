# M0-14 integration and overlapping-file matrix

Base `a395294d89933c96354ab38512609b1d08178a39`; PR #84 head `491862d485803f103529bf4b34abf0067f9fdbce` (open when read). The overlap column is computed from
`git diff --name-only a395294d89933c96354ab38512609b1d08178a39...491862d485803f103529bf4b34abf0067f9fdbce` and the explicitly listed proposed implementation targets.
It is not the truncated first page of GitHub PR files. Exact paths below are a planning target set, not edits made.
Refresh at Gate 1 review and before apply; changed member heads require renewed owner review.

| Proposed implementation target | In M0-14 diff? | Risk / required resolution |
|---|---|---|
| `services/submission/internal/adapter/outbound/outbox/relay.go` | YES — Direct bridge | Retain M0-14 Ready(), constructors, PayloadContext/PayloadAttemptID and lifecycle events while delegating mechanics |
| `services/submission/internal/adapter/outbound/outbox/relay_test.go` | YES — Direct tests | Port old test expectations to time-based states; preserve logging/correlation safety assertions |
| `services/submission/internal/adapter/outbound/outbox/observability_test.go` | YES — Direct tests | Retain TestRelayRestartKeepsOriginalBytesAndAcknowledgementSplit; adapt store stub, not correlation algorithm |
| `services/submission/internal/adapter/outbound/persistence/postgres/outbox.go` | NO — Store bridge | No M0-14 repository edit at snapshot; bridge explicit tx into shared store after integration |
| `services/submission/internal/adapter/outbound/persistence/postgres/outbox_observer.go` | YES — Direct observation | Read new lifecycle without hiding FAILED; retain read-only/freshness contract and legacy projection |
| `services/submission/internal/adapter/outbound/persistence/postgres/observability_integration_test.go` | YES — Direct tests | Reconcile observer fixtures/expected schema, retain sanitation and real read-only assertions |
| `services/submission/internal/domain/entity/outbox_message.go` | NO — Legacy mapping | Keep legacy identity/Attempt semantics; adapter maps to common publication |
| `services/submission/internal/application/port/outbound/submission.go` | YES — Direct ports | Preserve M0-14 OutboxObserver addition while replacing internal delivery interface |
| `services/submission/internal/adapter/outbound/judge/kafka_judge.go` | YES — Direct enqueue | Preserve correlation addition and original serializer; enforce same owning transaction |
| `services/submission/internal/adapter/outbound/judge/kafka_judge_test.go` | NO — Enqueue tests | Keep exact payload/Attempt/key regression checks with new store |
| `services/submission/internal/container/providers.go` | YES — Direct wiring | Compose M0-14 registry/hooks, not old provider snapshot; verify Wire version before generation |
| `services/submission/internal/container/app.go` | YES — Direct lifecycle | Preserve metrics server and ServiceStarted readiness wait; bound shared relay shutdown |
| `services/submission/cmd/server/wire_gen.go` | YES — Direct generated | Regenerate from integrated source; never hand-resolve generated snapshot |
| `pkg/schema/startup.go` | NO — Version gate | Change Submission expected version only; preserve merged M1-03 Problem version 2 |
| `scripts/test-postgres-integration.sh` | NO — Test runner | New separate fixture identity/suites; no edits to M0-14 runner or shared resources |
| `docs/codebase/ARCHITECTURE.md` | NO — source-grounded doc impact | Update only relay/storage/recovery facts after implementation; no native or member-proposal changes |
| `docs/codebase/FLOWS.md` | NO — source-grounded doc impact | Update only relay/storage/recovery facts after implementation; no native or member-proposal changes |
| `docs/codebase/DATA.md` | NO — source-grounded doc impact | Update only relay/storage/recovery facts after implementation; no native or member-proposal changes |
| `docs/codebase/CONCURRENCY.md` | NO — source-grounded doc impact | Update only relay/storage/recovery facts after implementation; no native or member-proposal changes |
| `docs/codebase/TECH_DEBT.md` | NO — source-grounded doc impact | Update only relay/storage/recovery facts after implementation; no native or member-proposal changes |
| `docs/codebase/DEVELOPMENT.md` | NO — source-grounded doc impact | Update only relay/storage/recovery facts after implementation; no native or member-proposal changes |
| `services/submission/Dockerfile` | NO — sender helper packaging | Package new bounded helper only after integration; no managed deployment changes |

Exact direct intersection: **10 files** out of 22 listed existing targets.
New `pkg/outbox/**`, the next Submission migration, new owner recovery CLI and new relay test files have no
path intersection with this pinned member tree. Their interfaces still require the integration/contract gates.
No production observability configuration, native fixture or member branch is an implementation target here.

## Protected dependencies — preserve; not M1-13 edit targets

| Exact member path | Risk / preservation requirement |
|---|---|
| `pkg/judge/job_message.go` | Optional correlation_id field; never remove/wrap or replace with an event ID |
| `pkg/judge/result_message.go` | Optional result correlation field; current Attempt fencing remains separate |
| `pkg/judge/correlation.go` | Reuse tolerant decoders, duplicate-property handling and legacy_attempt provenance; no reimplementation |
| `pkg/judge/correlation_test.go` | Retain old/new compatibility, metadata failure and provenance regressions |
| `pkg/requestctx/requestctx.go` | Canonical operation/correlation context behavior; no substitute local helper |
| `pkg/logger/safety.go` | Use safe logger; do not leak raw broker/database strings or payloads |
| `pkg/metrics/registry.go` | Private registry, fixed labels and existing metric names; no replacement registry |
| `pkg/metrics/observation.go` | Freshness/unavailable semantics and Exhausted <= Pending validation |
| `pkg/go.mod` | M0-14 dependency additions; avoid tidy overwrite before integration |
| `pkg/go.sum` | Preserve integrated module sums; no older lockfile restoration |
| `services/submission/internal/application/usecase/user/create_submission.go` | M0-14 context/logging; no business-flow refactor |
| `services/submission/internal/application/usecase/admin/rejudge_submission.go` | M0-14 diagnostic propagation; retain transactional row-lock eligibility |
| `services/submission/internal/application/usecase/result/apply_judge_result.go` | Preserve current-attempt and first-terminal-result effects |
| `services/submission/internal/container/correlation_integration_test.go` | Retain end-to-end unit/integration correlation assertions |
| `infra/kubernetes/observability/config/grafana/judging-overview.json` | Exhausted pending panel requires owner handoff for new lifecycle interpretation; no edit/deployment here |

All Worker/result-consumer correlation changes in PR #84 are protected dependencies, not scope to refactor
workers. No M0-14 native/load runner is invoked, copied or resealed. New alert assets need independent fixture
budget and approved private-evaluator loading; a handoff is not proof they are live.

## Work split after Gate 1 and separate apply authorization

- **Can proceed before M0-14 merge:** tasks 1.1–1.4: independent shared values, fake-time policy, common-store
  transaction/claim tests and synthetic compatibility harness; no existing relay, telemetry, wiring, judge
  structs, module manifests or runtime resources changed. Disposable DB tests require their own approved budget.
- **Must wait for integration:** tasks 2.1–3.3: first integrate the merged reviewed PR #84 baseline through develop,
  then schema/publisher/service bridge, observations, recovery, generation, integrated regressions and acceptance.
  An unmerged branch is not a dependency silently vendored by M1-13. Gate 1 does not authorize apply.
- **M1-06 handoff:** accepted envelope/key/UUID/dual-publication contract; real producer/schema work remains with
  its member. Shared synthetic fixtures are not a competing M1-06 inventory.

Refresh note: PR #84 advanced from 23b8442 to 4f1cef3 during planning. A committed name/stat diff showed no
pkg, Submission or Worker runtime changes between those snapshots; only the member progress record changed in
that selected scope. Additional changes were evidence/native-resource tooling, which are not M1-13 targets and
were not executed or modified. The full overlap/protected-path calculation was rerun at 4f1cef3.

Review refresh M1-13-01…05: pinned PR #84 to 491862d485803f103529bf4b34abf0067f9fdbce.
`git diff 4f1cef3..491862d -- pkg services/submission workers/judge` is empty: no newer committed runtime
changes in these seams. Other changes are member evidence/native tooling, not targets or executed fixtures.
Direct overlap remains 10 and protected dependencies 15. One non-overlapping existing target (Submission Dockerfile)
is added for the proposed supervised helper; a new cmd/outbox-sender binary is not a change to the member main.
Tasks 1.1–1.4 remain isolated and require Gate 1 plus bounded apply authorization; 2.1–3.3 wait for integration.

## Bounded apply refresh

PR #84 remains OPEN at `8af49e2406530d5522af4c500427d20924126884`; develop remains
`a395294d89933c96354ab38512609b1d08178a39`. Explicit object comparison
`git diff --stat 491862d485803f103529bf4b34abf0067f9fdbce..8af49e2406530d5522af4c500427d20924126884 -- pkg services/submission workers/judge`
is empty. New paths are member evidence/native tooling; none was executed or modified. The complete PR-path
intersection remains 10 direct overlaps and 15 protected dependencies. `pkg/outbox/**` has zero path intersection.
The original target/matrix rows remain accurate at this refreshed head. Only local shared code/tests/fixture
definitions and bounded-apply evidence were changed. Existing relay, publisher, schema version/migrations, wiring,
Dockerfile, judge contracts and module manifests remain untouched. Tasks 2.1–3.3 remain blocked.

## Revised-workload continuation refresh

PR #84 OPEN head `0a3ca4429c68e9a7ca66409125f09b90502879e2`; develop remains a395294.
`git diff --stat 8af49e2406530d5522af4c500427d20924126884..0a3ca4429c68e9a7ca66409125f09b90502879e2 -- pkg services/submission workers/judge`
is empty. The complete committed path intersection remains 10 future direct overlaps / 15 protected dependencies;
no pkg/outbox path overlaps. Current updates remain shared-only plus this change's records. No member branch,
worktree, native fixture, service, manifest or production schema/wiring was modified. PostgreSQL execution is held
for explicit M0-14 exclusive timing coordination; no fixture was started or borrowed. Product PR #91 is separate.

## Reviewed develop baseline reconciliation

Independent source review passed at `8e13b47d7bbba46ab3e611a778fdb1aeef7b5c69`. The authorized normal merge
`dec94a9ccda9ab542dcfef3de4e12e2f4fbfde71` imports reviewed develop
`eff1bd491e5ac03d76248430652f09997cba9dbc` (M1-03 via PR #87), without conflict or force-push.
The complete pkg/outbox tree is byte-identical to reviewed 8e13b47. M1-03's existing service changes, generated
contracts, Problem version 2 and owning migration/test tooling are baseline imports, not M1-13 authorship.
Current PR scope is checked against eff1bd4; historical M0-14 comparisons retain original a395294 as their base.
No old evidence is rewritten to imply it ran against this later baseline.

PR #84 is OPEN at `7ba7b59d0beeb17f35566aa36f1f989bc14ab618`.
`git diff --stat 0a3ca4429c68e9a7ca66409125f09b90502879e2..7ba7b59d0beeb17f35566aa36f1f989bc14ab618 -- pkg services/submission workers/judge`
is empty. New committed paths are member evidence/native tooling; none was executed or modified. Full member
intersection still gives 10 future direct targets and 15 protected dependencies; no pkg/outbox overlap. The
baseline merge does not integrate PR #84 or complete task 2.1. Tasks 2.1–3.3 remain blocked and unauthorized.

PR #91 is OPEN at `0bca0dadbe7d73e781ddc24241647993c4740509`, synchronized with eff1bd4 and awaiting normal
GitHub review. The Orchestrator approved its planning hypotheses, but explicitly kept repository acceptance
pending approval/merge. M1-13 verification continues independently; no NFR revision is imported from that branch.
If it later merges, synchronize only through reviewed develop and record the new baseline separately. PostgreSQL
execution still requires positive confirmation from both Orchestrator and M0-14 owner for the exclusive host window.
