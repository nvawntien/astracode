# M1-13 bounded apply checkpoint

Historical evidence at db21357d0f661e6ba4d6a6668a0a5498c3f4f111. The subsequent authorized revision is
[review-continuation.md](review-continuation.md); its task status/test counts supersede this checkpoint.

Gate 1 was independently approved at `3df0fbf4fc809284aaa8418d450339b0fce67c05`. This record covers only the
subsequently authorized tasks 1.1–1.4 on PR #89. Nothing here authorizes tasks 2.1–3.3 or fixture startup.
The [planning verification](verification.md) is historical; [progress](progress.md) describes the current state.

## Task and evidence matrix

| Task | Checkpoint result | Evidence / limit |
|---|---|---|
| 1.1 | Complete | Go 1.25.8; clean baseline pkg tests/vet; develop/member Git refresh; exact overlap verification |
| 1.2 | Complete for isolated shared scope | Immutable registry/values/ports, capacity reservations, clock/backoff, supervised sender; 22 outbox top-level unit/race tests PASS including subprocess helper entry point; production feasibility remains a candidate |
| 1.3 | Implemented, NOT complete | Owning-transaction PostgreSQL store, isolated schema/Compose definitions, nine compiling integration tests; all nine SKIP, no database evidence |
| 1.4 | Complete for synthetic scope | Dual-publication partial failure, replay/version switch, durable filesystem consumer effect, delayed stale sender and independent streams PASS under race detection |
| 2.1–3.3 | Blocked / unauthorized | Reviewed M0-14 integration, separate apply authorization and later resources required; no owning-service changes |

Three of 13 tasks are checked. A model store is not evidence of PostgreSQL isolation or Kafka broker behavior.
No production consumer, real M1-06 schema, migration/backfill, observation bridge or service integration is supplied.

## Changed files and compatibility

New code, tests and definitions are exclusively in `pkg/outbox/`:

- `publication.go`: validated, sealed immutable batches; stable reviewed lane/key/cohort mapping and fingerprint.
- `relay.go`: ports, capacity-first claiming, lease preflight/renewal, bounded lifecycle and time-based retry policy.
- `process_linux.go`: Linux supervised IPC/child lifecycle and existing-Sarama transport adapter candidate.
- `relay_test.go`, `process_linux_test.go`, `consumer_linux_test.go`: isolated unit/fake-clock/subprocess/synthetic tests.
- `postgres/store.go`, `postgres/store_integration_test.go`: shared store and opt-in disposable-fixture test code.
- `postgres/testdata/schema.sql`, `compose.yaml`, `bootstrap.sql`: independent fixture definitions, never installed here.
- `README.md`: package contract, composition responsibilities and unverified production limitations.

This change also updates tasks/progress/integration/verification and adds this evidence record and
`checkpoint-check.py` in its own change folder. Production migrations, services, Dockerfiles, module manifests,
judge contracts, accepted ADRs, main specifications, other member files and the delivery plan are untouched.
Original bytes and legacy identifiers are opaque; this package never replaces M0-14 correlation decoding or
AttemptID fencing. A synthetic legacy wrong-type diagnostic test proves byte preservation only, not integrated
judge compatibility. Required producer representation sets and globally unique UUID allocation across databases
remain producer responsibilities. Consumer deduplication commits identity and effect together.

## Exact local commands and results

Run from repository root unless an explicit subshell is shown. Tests use no database/broker/container.

- `git fetch origin develop refs/pull/84/head`: PASS; explicit immutable PR SHA used for comparisons (multi-ref
  FETCH_HEAD first entry is develop and is not used as the member identity).
- `gh pr view 84 --json headRefOid,state`: OPEN at `8af49e2406530d5522af4c500427d20924126884`.
- `git rev-parse origin/develop`: `a395294d89933c96354ab38512609b1d08178a39`.
- `git diff --stat 491862d485803f103529bf4b34abf0067f9fdbce..8af49e2406530d5522af4c500427d20924126884 -- pkg services/submission workers/judge`:
  empty. Changed member paths are evidence/native tooling, not shared runtime seams; none was executed.
- `(cd pkg && GOTOOLCHAIN=go1.25.8 go version)`: `go version go1.25.8 linux/amd64`.
- Baseline `(cd pkg && GOTOOLCHAIN=go1.25.8 go test ./...)` and `(cd pkg && GOTOOLCHAIN=go1.25.8 go vet ./...)`:
  PASS before implementation. Module AGENTS lookup found no additional pkg instructions.
- Final `(cd pkg && GOTOOLCHAIN=go1.25.8 go test ./...)`: PASS; PostgreSQL fixture tests opt out.
- `(cd pkg && GOTOOLCHAIN=go1.25.8 go test -race -count=1 -v ./outbox/...)`: PASS; same isolated test scope,
  PostgreSQL tests explicitly SKIP. The final whole-module JSON run below verifies the final source revision.
- Final `(cd pkg && GOTOOLCHAIN=go1.25.8 go test -race -count=1 -json ./... > /tmp/m113-checkpoint-race.json)`:
  exit 0; 50 top-level tests PASS across pkg, including 22 outbox tests; nine PostgreSQL tests SKIP; zero failures.
- Final `(cd pkg && GOTOOLCHAIN=go1.25.8 go vet ./...)`: PASS.
- `OPENSPEC_TELEMETRY=0 openspec validate fix-outbox-relay-delivery --strict --no-interactive`: PASS.
- `OPENSPEC_TELEMETRY=0 openspec validate --all --strict --no-interactive`: 12 passed, 0 failed; existing long-text
  informational notices remain. Existing config rule-shape warnings were handled manually; config unchanged.
- `python3 openspec/changes/fix-outbox-relay-delivery/checkpoint-check.py`: local links, Markdown tables,
  3/13 checkboxes, 30 future scenario mappings, overlap/protected paths and bounded changed-file scope verified.
- `docker compose -f pkg/outbox/postgres/testdata/compose.yaml config --quiet`: PASS; definition validation only;
  no daemon resource creation, startup, image pull or integration execution.
- `git diff --check` and `git diff --cached --check`: PASS; whitespace checks before checkpoint commit.

One initial unit assertion compared an `errors.Join` result by direct equality and failed in
`TestUnhealthyStopsNewClaims`. It was corrected to `errors.Is`; final unit/race checks PASS. No baseline failure
was accepted. Intermediate shell writes with incorrect module-relative documentation paths failed without changing
files; corrected repository-root writes and final scope checks cover the actual artifacts.

## Named executed coverage

| Requirement / scenario | Executed evidence | What remains unverified |
|---|---|---|
| Stable aggregate/key/lane mapping, cross-type consistency and metadata rejection | TestRegistryIntegrity, TestRegistryFingerprintAndCrossFactLane, TestCanonicalKeyAndLegacyOpaqueBytes | SQL registry/version uniqueness, real M1-06 mappings |
| Capacity saturation, expiry before send, stale completion | TestCapacityAndExpiredBeforeSend, TestOutageIdlePollingAndStaleCompletion | Database-clock lock contention / two real relay processes |
| Fake time, capped retry, five idle polls and extended dependency failure | TestPolicyFakeClockBackoff, TestLongDependencyOutageUsesCappedBackoff | Real dependency outage / reconnect |
| Ownership loss, cancellation and fail-closed sender admission | TestRenewalLossCancelsBoundedWork, TestUnhealthyStopsNewClaims, TestProcessConfigurationAndUnhealthyClose | Uninterruptible kernel cleanup / real DB ownership loss |
| Hung initialization, Send and Close, blocked IPC / oversized reply | TestProcessDeadlineHungSendCloseAndIPC | Real broker hang/ack uncertainty |
| Bounded slots, cancellation, shutdown, kill and reaping | TestProcessCapacityCancellationAndShutdown, TestProcessSingleRunnerCapacityOwner | Production limits/container PID 1 |
| Parent death and non-root orphan cleanup | TestProcessParentDeathAndReaping | Actual deployment init/subreaper behavior |
| No inherited environment/database secret or unintended opened secret descriptor; sanitized stderr | TestProcessNormalIsolationAndInitialization | Production broker-only config construction/packaging |
| Dual partial failure, ACK/status split, restart and immutable resend | TestDualPublicationRecovery, TestDualPublicationDurableEffect | PostgreSQL/Kafka fault injection |
| Version switch, unsupported sibling and replay | TestVersionSwitchReplay, TestDurableSyntheticConsumerRestartAndConcurrency | Real consumer/schema rollout |
| First-progress ordering, independent lanes and late duplicate effect | TestOrderedStreams, TestDelayedSenderAfterLeaseRecovery | SQL concurrency and real broker delivery |

Nine unexecuted PostgreSQL tests are: TestPostgresAtomicEnqueueAndImmutableBytes,
TestPostgresDuplicateAndSiblingFailureRollsBack, TestPostgresConcurrentClaims,
TestPostgresPostLockClockAndStaleOwner, TestPostgresOrderedCommitRollbackAndLaneProgress,
TestPostgresMappingEvolutionRequiresDrain, TestPostgresRecoveryAuditAndCorruptRefusal,
TestPostgresCountersAndDueTime, TestPostgresSameVersionDriftAndConcurrentEvolution.
They require exact non-skipped PASS before task 1.3 completion. Their SQL/driver behavior is not proven by compilation.

## Sender feasibility evidence and limits

The tested adapter uses the existing Sarama SyncProducer; SendMessage/Close have no context. They run in a
supervised child, not a supposedly cancellable goroutine. Capacity is reserved before claims; there is no claimed
backlog waiting for a process slot. Lease preflight requires send + cleanup margin. The parent limits IPC size,
uses a sanitized environment/private pipes, kills the process group on deadline/cancellation/ownership loss, joins
pipe work and reaps before returning capacity. An incomplete cleanup marks unhealthy, retains its slot and refuses
new sends; shutdown reports unhealthy. Tests inject the unhealthy state; kernel-uninterruptible cleanup is not
forced. Child-death behavior is verified using process-local non-root subreaping, without global host changes.

In the final race run, three successful synthetic helpers started and were reaped; sum of started-to-Wait lifetimes
was 32.262763ms and peak helper RSS was 31,928KiB. Real Sarama initialization against a refused loopback endpoint
started/reaped one helper in 13.583541ms with peak RSS 32,184KiB. These are instrumented test-binary samples, not
benchmarks, healthy Kafka handshake/production startup measurements, throughput claims or W=4 memory guarantees.
Test deadlines for hung equivalents are 250ms plus a bounded 1s cleanup allowance; production defaults remain
30s send and 5s cleanup. Production helper packaging, container compatibility/reaping, PID/FD/memory pressure,
authenticated healthy connections, per-publication startup overhead and permissible total resource cost require
separate evidence. If that cost is unacceptable, return a focused alternative for review; do not weaken bounds.

## Independent fixture requirements and proposed budgets — not authorization

| Phase | Proposed independent resource budget | Required evidence / isolation |
|---|---|---|
| Task 1.3 PostgreSQL | One PostgreSQL 15.6 container, 1 CPU / 512MiB, 256MiB tmpfs; test process 1 CPU / 256MiB; 10 minute wall limit | Explicitly marked m113_outbox_fixture DB, ephemeral loopback port, unique per-test schemas, max eight connections, final cleanup; all nine tests PASS without skips |
| Sender feasibility | Separate Kafka fixture up to 1 CPU / 1GiB; parent + max four helpers up to 1 CPU / 512MiB; 15 minute wall limit | Healthy initialization, authenticated config, cancellation/ack uncertainty, non-root disposable-container PID 1 reaping; no production/helper packaging or service edits |
| Later tasks 3.1+ | Separate reviewed combined budget after M0-14 integration and apply authorization | Independent DB/Kafka crash/restart/failure protocol; no native/shared benchmark resources |

These are proposed ceilings to review, not measured sufficiency or permission to create resources. The checked-in
Compose definition covers only PostgreSQL. No Kafka fixture was started or borrowed. Test opt-in requires both
M113_OUTBOX_ALLOW_FIXTURE=1 and a private DSN; the fixture verifies exact database name and marker before DDL.
No secrets are recorded. No managed deployment, privileged container or host configuration change is proposed.

`make test-quick` / `make test` were not run: wrappers create environment state and run broad unrelated suites.
Scoped pkg checks were used for this bounded authorization. No database, broker, Docker fixture, native M0-14
acceptance, shared benchmark, migration/cutover, live alerts, Azure or deployment operation was run locally.
Unchanged repository CI is observed after push; its existing PostgreSQL suites do not execute these new opt-in
store tests, and its judging/benchmark checks are not shared-outbox acceptance evidence.

## Remaining owner handoffs and stop boundary

M0-14: 10 future direct overlaps and 15 protected dependencies unchanged at the refreshed head. Preserve its
correlation/AttemptID implementation, Ready/lifecycle, private metrics and freshness. Review legacy exhausted
history versus FAILED and dashboard/alert interpretation only after integration. No member worktree was touched.
M1-06: owner review of real aggregate/type/version cohort/lane/key mappings and full required publication sets,
producer validators, envelope/UUID conventions and migration barriers; no schema/inventory takeover.
Infrastructure/Orchestrator: separate fixture budget and later helper feasibility/cutover/packaging review.
Delivery-plan corrections remain the proposals in handoffs.md; no delivery plan edits.

Stop here for independent bounded-checkpoint review. No tasks 2.1–3.3, Gate 2, administrator bypass, merge,
archive or deployment. Exact commit SHA, PR head and asynchronous CI results are recorded in PR #89 and the final
response; no self-referential evidence commit is needed.
