## 1. Isolated shared work — only after Gate 1 and separate apply authorization

These tasks can proceed before PR #84 merges without editing its overlapping/protected files. Gate 1 and bounded apply for 1.1–1.4 were explicitly approved.
Checkboxes below reflect only executed evidence; see baseline-reconciliation.md for the latest evidence and preserved historical checkpoints. Test names in the original
scenario map remain future evidence unless that record identifies an executed result. Disposable resource tests need independent authorization
and budget; no M0-14 fixture/native runner or shared benchmark is used.

- [x] 1.1 Recheck develop, PR #84 head, module AGENTS and M1-06 handoff against integration.md; freeze approved contract/target set and establish Go 1.25.8. Verify recorded Git SHAs, regenerated overlap intersection and `GOTOOLCHAIN=go1.25.8 go version`; stop for renewed review if scope/contract changed.
- [x] 1.2 Implement shared immutable values, ports, fake-clock backoff and bounded sender loop under pkg/outbox without service imports or manifest changes. Verify planned policy/ownership tests with `(cd pkg && GOTOOLCHAIN=go1.25.8 go test -race ./outbox/...)`, including five idle polls, long outage, capacity saturation, expired-before-send, cancellation, nonreturning transport/Close supervision and stale-token completion; no goroutine wrapper is accepted as cancellation.
- [x] 1.3 Implement owning-database shared store and isolated schema fixture for fact guards, atomic multi-publication enqueue, stream sequencing, fenced claims and failed-head barriers. Verify planned PostgreSQL tests for concurrent transactions, rollback, commit-order inversion, two owners, post-lock database-clock expiry, conflicting lane/key metadata, same-sequence uniqueness, concurrent mapping evolution, stale claim and stale recovery action; require exact PASS with no skip using a separately provisioned disposable fixture, never a shared DB.
- [x] 1.4 Build synthetic domain consumer/replay harness and delayed-sender fault tests for dual-version partial failure, unsupported sibling, version switch, immutable replay and fair independent streams. Verify planned TestDualPublicationRecovery/TestVersionSwitchReplay/TestOrderedStreams tests under `go test -race`; record that this does not implement M1-06 schemas or real producers.

## 2. M0-14 integration gate and owning-service changes — wait for PR #84 merge

- [ ] 2.1 Integrate the reviewed merged M0-14 develop baseline normally, refresh every integration.md row with its owners and preserve its correlation helpers/tests, Ready contract and private registry. Verify exact head ancestry, no member-branch changes, no replacement correlation implementation and clean module tests before proceeding; establish Wire v0.7.0 command in the correct module before any generation.
- [ ] 2.2 Add the next unused Submission Goose migration for common owner-local tables/backfill and update only Submission expected version. Verify fresh/upgraded migration fixtures, stable legacy mapping, all state/count/key/payload/Attempt equivalence, exhausted-work visibility and no automatic published resend; verify released migration immutability and old-binary startup refusal, concurrent surviving old writers/cached publishers, durable legacy freeze and separately evidenced old-publisher exclusion, bounded resumable backfill, interrupted-batch checkpoints and forward-only recovery before/after new writes. Startup checks alone are not cutover fencing; managed boundary operations require separate infrastructure authorization. Cutover rehearsal uses only an independently approved disposable target.
- [ ] 2.3 Bridge Submission enqueue to the shared store using the existing transaction context and preserve publisher serialization/correlation. Verify create/rejudge rollback, missing transaction rejection, atomic dual-publication rollback, exact legacy key/bytes and no change to cooldown/current-Attempt rules using module-scoped publisher/use-case tests.
- [ ] 2.4 Replace service-local mechanics with a thin shared-relay adapter and integrated hooks; preserve constructors/Ready/lifecycle shutdown and regenerate Wire output only with the verified toolchain. Verify service startup/readiness/cancellation tests, M0-14 byte/acknowledgement-split regression and no leaked sender work, reaping before slot reuse and fail-closed unhealthy shutdown when cleanup fails; compare generated/source diff.
- [ ] 2.5 Add owner-local metadata-only inspect and explicit-ID FAILED recovery CLI with expected generation/state, unique recovery action and append-only audit. Verify unauthorized/claimed/published/stale-action rejection, repeated action idempotency and identity/bytes/order preservation; refusal of corrupt/non-requeueable obligations; no claim that requeue repairs bytes, no public route, skip-barrier or bulk destructive reset. Irreparable work requires separate reviewed remediation, retaining its barrier.
- [ ] 2.6 Implement fresh read-only lifecycle observation, legacy compatibility projection, bounded diagnostic hooks and isolated alert assets/rule tests. Verify no sensitive data, observation unavailability/staleness, multiple replicas, actual invocation versus dispatch reservation, known failure versus uncertainty, legacy baseline/threshold versus FAILED, and FAILED/blocked visibility and firing/resolution of the three draft alerts. Obtain M0-14 owner review of the internal operator interpretation change; runtime loading/visibility needs separately authorized private evaluator evidence, not a production config edit.

## 3. Integration evidence and completion preparation — no deployment implied

- [ ] 3.1 Extend independently named PostgreSQL/Kafka fixture runner coverage for two relay processes, broker restart/outage, crash after claim/ack, failed status write, lease expiry, delayed stale sender and independent streams. Verify zero lost committed obligations, no later first-progress past a blocked head, permitted duplicates with one durable effect and preserved migration counts; reconcile outcomes against the scenario matrix below. Do not run native M0-14 fixtures or shared benchmarks.
- [ ] 3.2 Run integrated legacy old/new job/result diagnostics and result-fencing regressions, reusing M0-14 tests/helpers. Verify invalid/duplicate/wrong-type correlation, original stored bytes, legacy_attempt provenance, stale old-Attempt results and first-terminal-result behavior with Go 1.25.8 module test/vet/race checks; do not modify Worker behavior or replace its decoder.
- [ ] 3.3 Update source-grounded codebase/recovery docs and contract links, record exact evidence/skips in progress.md, and run required `make test` plus `openspec validate fix-outbox-relay-delivery --strict --no-interactive` in the authorized isolated setup. Verify all delta scenarios have named passing evidence and that evaluator loading/cutover readiness is separately documented before requesting Gate 2. No archive, merge or deployment follows automatically.

## Scenario-to-evidence map

| Delta scenario | Task evidence |
|---|---|
| Required representation fails validation | 1.3 + 2.3 atomic owning-transaction rollback |
| Partial dual publication | 1.4 + 3.1 independent status and retry |
| Concurrent publishers and stale completion | 1.2 + 1.3 + 3.1 token/fence and two-process proof |
| Publisher stops during delivery | 1.3 + 3.1 lease expiry/reclaim |
| Delayed head and independent streams | 1.3 + 1.4 + 3.1 failed/retry head versus fair progress |
| Commit order and version independence | 1.3 + 1.4 + 3.1 concurrent commit inversion and lane isolation |
| Extended outage and restart | 1.2 + 3.1 time eligibility, capped backoff and broker recovery |
| Permanent failure | 1.2 + 2.5 + 2.6 visible quarantine, requeue classification and separate remediation boundary |
| Acknowledged delivery loses status write | 2.4 + 3.1 unchanged resend and one consumer effect |
| Unsupported version followed by supported version | 1.4 supported consumer history not poisoned |
| Version switch and replay | 1.4 backlog + durable deduplication preserved |
| Observation or delivery fails | 2.6 + 3.1 freshness and alert evaluation; loading evidence separate |
| Recovery competes with publishers | 1.3 + 2.5 fencing/terminal state/action idempotency |
| Creation or Rejudge rolls back | 2.3 + 3.2 existing atomic application behavior |
| Legacy backlog migration | 2.2 + 3.1 counts/identities/bytes/state proof |
| Mixed legacy diagnostic payloads | 2.4 + 3.2 retained M0-14 helpers and fixtures |
| Redelivery after Rejudge | 3.1 + 3.2 current Attempt fence and one terminal effect |
| Conflicting or undeclared lane | 1.3 + 1.4 transaction rejection and registry validation |
| Same sequence collision | 1.3 uniqueness constraints and atomic rollback |
| Concurrent mapping evolution | 1.3 + 1.4 registry/version fences and drain barriers |
| Saturated execution capacity | 1.2 reserved slots and no claimed backlog |
| Expired before send | 1.2 + 1.3 preflight and no-send counter assertion |
| Expiry during database lock wait | 1.3 + 3.1 lock contention and fresh clock proof |
| Hung transport and shutdown | 1.2 + 2.4 + 3.1 bounded helper termination/reaping and no replacement accumulation |
| Old writer survives cutover | 2.2 + 3.1 durable DB and independently evidenced publisher exclusion |
| Interrupted migration batch | 2.2 atomic checkpoint/batch and exact restart reconciliation |
| Recovery before and after new writes | 2.2 + 3.1 failed activation, forward-only recovery and rollback rejection |
| Corrupt persisted publication | 2.5 quarantine refusal with audit/barrier preserved |
| Repairable configuration failure | 1.2 + 2.5 configuration retry and unchanged immutable bytes |
| Failure threshold versus permanent state | 2.6 baseline/failure/send/uncertainty/freshness cases |

## Historical bounded apply checkpoint

Tasks 1.1, 1.2 and 1.4 have isolated unit/race evidence; 1.3 is implemented but remains unchecked because
all eleven PostgreSQL integration tests skipped without separately authorized resources. A test-port model and
filesystem consumer are not database/Kafka acceptance evidence. Tasks 2.1–3.3 remain blocked on reviewed M0-14
integration and further apply authorization. No Gate 2, merge, archive, deployment or fixture startup is implied.

## Revised findings: scenario-to-evidence additions

| Delta scenario | Task evidence |
|---|---|
| Busy slot and eligible backlog | 1.2 TestSchedulerIndependentSlotsAndBacklog (isolated race PASS; real Kafka performance pending) |
| Completion without dispatch or valid acknowledgement | 1.2 model test PASS; 1.3 TestPostgresDispatchStateEnforcement (PASS: single fixture at reviewed f2b46a3) |
| Unresolved dispatch cannot be released or deferred | 1.2 model test PASS; 1.3 TestPostgresDispatchStateEnforcement (PASS: single fixture at reviewed f2b46a3) |
| Expired dispatch counted once | 1.2 model test PASS; 1.3 TestPostgresExpiredDispatchUncertaintyExactlyOnce (PASS: single fixture at reviewed f2b46a3) |
| Expired undispatched claim does not imply send | 1.2 model test PASS; 1.3 TestPostgresExpiredDispatchUncertaintyExactlyOnce (PASS: single fixture at reviewed f2b46a3) |
| Child exit before cleanup and recycled identity | 1.2 TestCleanupCannotSignalRecycledIdentity + process race tests PASS |

PostgreSQL execution is pending explicit M0-14 timing coordination, per the user's subsequent instruction.
Task 1.3 stays unchecked; target remains 3/13 completed. Workload PR #91 is unmerged and changes no accepted
requirement for this change. See review-continuation.md for finding dispositions and sender alternatives.

## Historical baseline reconciliation checkpoint

Source review accepted I01–I04 at 8e13b47. Reviewed develop eff1bd4 is now included by a normal merge; the
reviewed shared source/tests/fixtures remain unchanged. This does not execute or complete task 2.1, which still
requires M0-14 integration. Workload PR #91 remains unmerged and is not a prerequisite for independent shared
verification. All eleven PostgreSQL tests remain unexecuted pending the required positive dual-owner window
confirmation, so 1.3 remains unchecked and accounting stays 3/13. No replacement fixture or Kafka run is authorized.
A focused future healthy-broker experiment is documented in sender-feasibility-plan.md, without new sender code.

## Current checkpoint: task 1.3 verified

The explicit dual-owner exclusive window (2026-12-06 11:07–11:17 UTC) was confirmed. One independently owned
PostgreSQL fixture ran at reviewed f2b46a3, under the coordinated measurement lock and enforced resource caps.
All eleven PostgreSQL tests PASS without skips; 8.90s including cleanup, owned resources/port absent and lock
release verified. See postgres-verification.md and evidence/postgres-20261206T111012Z. Task 1.3 is now complete;
accounting is 4/13. Earlier skipped/pending statements above are historical, not current results. Source/tests
were unchanged; no demonstrated defect required refactoring. Tasks 2.1–3.3 remain blocked/unauthorized; Kafka,
persistent sender, Gate 2, merge, bypass, archive and deployment remain unauthorized.

## Owner-authorized final sprint fixture correction

- [x] Reproduce parent-death PID marker creation race causally, publish the complete marker atomically in the test helper, and verify unchanged SIGKILL/reaping/deadline assertions. No sender/adapter runtime change or frozen-pin update.
