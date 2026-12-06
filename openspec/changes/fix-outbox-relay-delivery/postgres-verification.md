# Task 1.3 — single bounded PostgreSQL verification

Result: **all eleven PostgreSQL integration tests PASS, no skips or test failures** on independently reviewed source
`f2b46a3a524d3dc0a07118cf31277d36c70ad352`. The shared core, test source and fixture schema were unchanged.
Task 1.3 is complete; accounting advances from 3/13 to **4/13**. This is owning-store integration evidence, not
Kafka delivery, production Submission integration, sender feasibility or full Contest acceptance.

## Authorization, coordination and exact attempt

The user explicitly confirmed the requested dual-owner exclusive M1-13 window **2026-12-06 11:07:00–11:17:00 UTC**,
that no resource-sensitive M0-14 execution was active or would start, and that the coordinated lock had been released
for acquisition. No fixture had been started by that coordination check. This was positive confirmation in response
to the question explicitly requiring both Orchestrator and M0-14 owner approval, not inference from old cleanup.

One wrapper invocation: `python3 /tmp/m113-pg-once.py`. The exact executed source is preserved as
[evidence runner](evidence/postgres-20261206T111012Z/runner.py.txt), not an instruction or authorization to rerun.
It acquired `/var/tmp/m014-native-measurement.lock` with nonblocking exclusive flock, then inspected actual /proc
workloads, running container names, memory/load and project-name collisions before build/start. No conflicting
Go/benchmark/native workload or M0-14/benchmark container was detected. It did not stop or modify other work.

- Owned project: `m113-pg-4f1bd444ad79`; exactly **one** Compose startup command, no image pull/replacement.
- Source: f2b46a3; Go binary reports **go1.25.8**; binary/schema/test-source SHA-256 in provenance.json.
- PostgreSQL image: cached `postgres:15.6-alpine`, immutable ID/digest
  `sha256:8a8d55343d6fc456cb183453e3094ff140b984157b36b48f817dd581654f2aec`.
- Start: **11:10:12.537522 UTC**; initial cleanup finished **11:10:21.434458 UTC**.
- Lifecycle including build/start/tests/diagnostics/initial cleanup: **8.896779 seconds**.
- Independent post-cleanup and lock availability verification: **11:11:00.389343 UTC**, less than 48 seconds from
  attempt start and still within the approved ten-minute window. The same shared lock was immediately released.

[Result/command history](evidence/postgres-20261206T111012Z/result.json),
[host activity](evidence/postgres-20261206T111012Z/host-activity.json) and
[provenance](evidence/postgres-20261206T111012Z/provenance.json) retain timestamps, limits and source identity.
No changes were made to the shared lock file's contents or ownership, and it was not unlinked.

## Enforced limits and owning-database identity

| Resource | Enforced / observed proof |
|---|---|
| PostgreSQL CPU | Docker NanoCpus 1,000,000,000: 1 CPU |
| PostgreSQL RAM | Docker Memory 536,870,912 bytes: 512MiB |
| PostgreSQL data tmpfs | `rw,nosuid,nodev,size=256m` |
| Network | Ephemeral host port 32811 bound only to 127.0.0.1; fresh uniquely labelled project/network |
| Test process CPU | Actual kernel cgroup cpu.max = `100000 100000`: 1 CPU |
| Test process RAM | Actual memory.max = 268,435,456 bytes: 256MiB; memory.swap.max = 0 |
| Process execution | Transient user services; no privileged container/global host change; runtime/timeouts bounded |
| Wall time | <48s through independent cleanup confirmation, within 600s and the approved UTC window |

The build service also used CPUQuota=100%, MemoryMax=256MiB and zero swap; it completed successfully. The test
service rechecked its actual kernel caps before exec; runtime was 1.133s, CPU time 116ms, recorded memory peak
23.2M with zero swap. These are fixture observations, not production resource sizing or a performance benchmark.
[Database limits](evidence/postgres-20261206T111012Z/database-limits.json),
[test cgroup limits](evidence/postgres-20261206T111012Z/test-limits.json) and
[executed test wrapper](evidence/postgres-20261206T111012Z/exec-test.py.txt) provide the enforcement evidence.

Before any test DDL, startup verified current_database=m113_outbox_fixture and the exact database comment
`M1-13 disposable isolated fixture`. The tests independently enforce this guard, create one unique schema per
test and remove only that schema. Local fixture trust authentication had no password/real credentials; no application
database, shared service or native fixture was accessed. The test command used the allocated loopback port.

## Executed tests and applicable acceptance evidence

Exact test-binary invocation: `postgres.test -test.v -test.count=1 -test.timeout=120s -test.run=^TestPostgres`,
under the constrained transient user service. This is a real PostgreSQL run, not a port model or skipped suite.
The prior unit/race evidence remains separately scoped; this database run used the ordinary non-race test binary.

| Test — all PASS | Verified behavior |
|---|---|
| TestPostgresAtomicEnqueueAndImmutableBytes | Explicit owning transaction, atomic rollback, copied original bytes/time precision and one preflight reservation |
| TestPostgresDuplicateAndSiblingFailureRollsBack | Sibling identity collision rolls back fact/publications/sequence; distinct facts cannot reuse event UUID |
| TestPostgresConcurrentClaims | Concurrent claim transactions produce distinct current owners |
| TestPostgresPostLockClockAndStaleOwner | Expiry after lock wait uses fresh DB time; stale completion fenced |
| TestPostgresOrderedCommitRollbackAndLaneProgress | Stream-serialized commit order, failed-head barrier and independent lane progress |
| TestPostgresMappingEvolutionRequiresDrain | Unresolved stream cannot change mapping; old writer fenced, sequence preserved |
| TestPostgresRecoveryAuditAndCorruptRefusal | Idempotent audited recovery; stale action/corrupt obligation refused with barrier retained |
| TestPostgresCountersAndDueTime | Dispatch reservation, uncertainty, known failure and time eligibility stay distinct |
| TestPostgresSameVersionDriftAndConcurrentEvolution | Conflicting same-version metadata rejected; concurrent mapping transition fenced |
| TestPostgresDispatchStateEnforcement | Current preflight + valid ACK required; no fabricated pre-send outcome or unresolved release/deferral |
| TestPostgresExpiredDispatchUncertaintyExactlyOnce | Failed ACK write remains unresolved; eight concurrent recovery claimants account old dispatch once; undispatched expiry adds nothing; repeated/stale outcomes rejected |

[Complete test output](evidence/postgres-20261206T111012Z/tests.txt) contains eleven top-level PASS lines, final PASS,
service exit 0 and no SKIP/FAIL. No source defect was demonstrated and no refactor or test weakening was needed.

Two early readiness probes returned exit 2 while the same PostgreSQL container initialized; the third verified
its marker. These were bounded readiness polling, not replacement fixtures or repeated tests. Negative SQL cases
intentionally exercise duplicate constraints, corrupt data and a fixture ACK-write trigger; their expected errors
remain in [database diagnostics](evidence/postgres-20261206T111012Z/db-logs.json). The temporary build/test units
were automatically collected after success, so subsequent scoped stop commands returned 5 (not loaded); independent
is-active verification showed both inactive. All command exit codes are retained rather than hidden.

## Cleanup, retained evidence and scope

Compose down ran once for this uniquely owned project, with volumes/orphans scoped to that project. Label-filtered
checks found no remaining owned containers, networks or volumes; the ephemeral port refused connections. Both
owned transient services were inactive. Nonblocking reacquisition/release proved the coordinated lock was free.
[Independent cleanup proof](evidence/postgres-20261206T111012Z/post-cleanup.json) supplements the wrapper's own
cleanup result. No automatic replacement, budget expansion, Kafka fixture or persistent sender execution occurred.

The [SHA-256 manifest](evidence/postgres-20261206T111012Z/sha256.json) covers the retained command/result, wrapper,
cgroup, marker, test and diagnostic records. The compiled binary and raw unrelated running-container names remain
local in `/var/tmp/m113-pg-4f1bd444ad79`; provenance retains binary and raw-inspect/inventory hashes. Committed
inspection evidence includes only owned limits/identity, and host evidence records no conflicts plus aggregate count.
Raw Compose up/down/database outputs contain terminal padding flagged by the initial staged whitespace check.
They are retained losslessly as JSON text plus raw SHA-256, preserving exact UTF-8 bytes without normalization;
the raw .txt files also remain in the local diagnostic directory. The final whitespace check passes.
Historical checkpoints, benchmark/native evidence, accepted ADRs and member worktrees are unchanged.

Post-run checks: evidence hashes/limits/timestamps/test counts/cleanup/source equality plus documentation/scope
validation via checkpoint-check.py; strict OpenSpec change/all-item validation; whitespace. Exact commands/results
and final commit CI are recorded in PR #89. No second PostgreSQL execution is needed or authorized by these checks.
Normal CI does not substitute for or rerun this opted-in shared-store fixture.

PR #91 remains pending normal GitHub review; its NFR-C01 proposal is not an accepted repository requirement.
Tasks 2.1–3.3 remain blocked on reviewed M0-14 integration and separate authorization. The sender feasibility plan
is accepted only as a future experiment proposal: no Kafka, persistent sender, Gate 2, merge, bypass, archive,
deployment or Azure operation. Stop for independent review at **4/13**.
