# Revised workload continuation: bounded implementation evidence

User authorization: continue isolated tasks 1.1–1.4 and address M1-13-I01…04, without service integration.
Baseline reviewed commit: db21357d0f661e6ba4d6a6668a0a5498c3f4f111. Prior checkpoint evidence is retained in
[bounded-apply-evidence.md](bounded-apply-evidence.md). This record supersedes its current task/test counts.

## Separate product requirement proposal

[PR #91](https://github.com/nvawntien/astracode/pull/91), commit f8b024469529f781e6d0eabe2672791c37a239ee,
uses a separate docs/revise-launch-workload branch/worktree from develop a395294. It proposes 1,395 contest
submissions/90 minutes, separately models practice/custom/read/connection/publication traffic and separates launch,
headroom and stress. All 74 other NFR rows are byte-identical to develop. It is **unmerged**, not an accepted
requirement for PR #89. No product NFR/document or accepted ADR changes are included in this implementation PR.

The old assertion that a theoretical 2-publication/s ceiling is below proposed sustained submission demand is
withdrawn: proposed sustained contest demand is 0.5/s, plus assumed practice. That does not equate submissions to
publications. Jobs, domain-fact representations, destinations, results and retry recovery have separate counts.
This continuation removes avoidable scheduler delays for correctness/utilization and burst recovery, without
claiming a required 5-submission/s launch workload or demonstrating any actual Kafka/Contest capacity.

## Finding disposition and evidence matrix

| Finding | Implementation | Executed evidence | Remaining proof |
|---|---|---|---|
| M1-13-I01 | W independent workers; claim one head after reserving a slot, immediate successful backlog check, poll only idle/dependency error; one Run owner | TestSchedulerIndependentSlotsAndBacklog holds one slot and drains 24 independent obligations through the other without advancing its idle clock; cancellation/slot cleanup pass under race | Actual broker throughput, sustained workload, resource sizing and producer integration |
| M1-13-I02 | Complete requires current unresolved dispatch + live fence and nonnegative ack coordinates; Retryable/Uncertain require dispatch; Deferred/Release/pre-send quarantine reject unresolved dispatch | TestDispatchStateAndDurableUncertaintyModel covers absent/invalid/stale completion, fabricated pre-dispatch outcomes, forbidden release/deferral and known failure | TestPostgresDispatchStateEnforcement compiled but SKIP; no SQL execution proof |
| M1-13-I03 | Atomic takeover counts unresolved old reserved generation once and records outcome_generation with the new generation/token; undispatched expiry/resolved outcomes add nothing | Same model test covers ACK write failure, repeated recovery, undispatched expiry and confirmed failure separation | TestPostgresExpiredDispatchUncertaintyExactlyOnce compiled but SKIP; includes ACK-write fault and eight competing recovery claimants |
| M1-13-I04 | Only group signal precedes the only Wait; child remains unreaped with PID/PGID reserved until signaling; repeated cleanup shares completion | TestCleanupCannotSignalRecycledIdentity rejects repeat signals after simulated identity recycling/concurrent cleanup; actual early-exit/oversized IPC, parent-death, hang/cancel/reap process tests pass | Production container init/PID limits and uninterruptible kernel cleanup |

These dispositions are implementation plus isolated evidence, not database/Kafka runtime acceptance. In particular,
I02/I03 persistence regressions remain unverified until all PostgreSQL tests run without skips.

## Dispatch transitions and preserved semantics

Preflight atomically reserves dispatch_generation once. Complete also records outcome_generation and ACK metadata;
partition zero and offset zero are valid, negative coordinates are invalid. Claimed state, token/generation and
fresh database expiry remain required for every mutation. A reservation cannot be reused for another generation.

Retry persists exactly one durable known/uncertain outcome for a reserved generation. Deferred is an undispatched
claim scheduling operation. Release and pre-send quarantine cannot erase an unresolved reservation. Therefore a
post-preflight capacity/deferred/no-start report is conservatively uncertain in the runner. That uncertainty is
about a reserved operation without durable resolution, not proof of invocation, delivery or known failure.

Claim takeover updates the uncertainty counter, outcome marker and replacement ownership atomically under the
same PostgreSQL row lock. Repeated takeover of a subsequent undispatched claim cannot count the old dispatch again;
old owners cannot append outcomes. Known failures and existing legacy baseline remain separate. Fixture-only
schema adds the marker and PUBLISHED constraints; no production migration or legacy cutover is attempted.

The process supervisor now finishes bounded IPC, signals its still-unreaped group and only then starts Wait.
On failure/cancellation it uses the same path. A normal reply is written only after Send and Close complete;
intentional supervisor termination is not a negative broker acknowledgement. It joins pipe workers and reaps
before releasing capacity; cleanup failure retains the slot and stops admission. The private lifecycle prevents
another signal after reaping begins, including a child that exited before IPC parsing. No new runtime dependency,
privilege, global host configuration or replacement correlation implementation is introduced.

## Sender cost and simpler alternatives — review input, not replacement

The [accepted topology](../../../docs/architecture/adr/0004-azure-topology-and-subscription-layout.md) App VM
planning shape is 2 vCPU / 8GiB shared across services, data stores, control plane and telemetry. A process and
Sarama connection initialization per publication incurs Go startup, allocation, metadata/authentication/TLS work,
connections/FDs and reaping overhead even at low demand. W=4 is a bounded candidate default, not a measured optimum.
No producer/service configuration changes or extra workers are prescribed by the revised product hypothesis.

Under PR #91's illustrative assumptions, existing jobs arrive at 0.29/s middle / 0.54/s sustained final / 2.04/s
short burst including practice; adding one dual-version fact gives 0.87 / 1.62 / 6.12 publications/s in the example
owning relay. Those are assumptions, not an approved M1-06 inventory. Helpers restart at publication rate, not
merely contest submission rate. Recovery adds demand. Low arrival rates may leave almost all slots idle; prompt
independent slot reuse still avoids adding an unnecessary poll delay to eligible work.

| Option | Simplicity/cost | Evidence and decision |
|---|---|---|
| Current per-publication supervised SyncProducer | Small one-request protocol, straightforward kill/reap ownership; repeated process/client startup and metadata/auth handshakes | Retained candidate. Local hangs/reaping/isolation pass; healthy Kafka connection/resource cost unmeasured |
| In-process SyncProducer with socket timeouts or goroutine wrapper | Fewer process starts, reusable connections | Existing dependency has uncancellable SendMessage/Close; wrapper cannot terminate hung work or prove bounded shutdown. Does not satisfy reviewed lifecycle guarantees |
| In-process AsyncProducer | Can bound enqueue select and reuse transport | Async shutdown/blocked transport still lacks proven hard cancellation/reaping; no evidence supporting replacement under current guarantees |
| Persistent supervised child per slot | May amortize connections/startup; keeps hard process boundary | Feasible design direction, not implemented/proven. Adds framed request identities, one in-flight request, restart/config rotation/uncertain-reply handling and kill/reap fencing. Requires focused design review and later Kafka evidence before replacement |

Latest local race samples: three synthetic successful helpers started/reaped; sum started-to-Wait lifetime
45.72044ms, peak helper RSS 30,992KiB. One real Sarama initialization at a refused loopback endpoint took
13.729302ms started-to-Wait with 31,120KiB peak RSS. These instrumented test-binary samples exclude a healthy
broker handshake and are not production per-message costs, throughput, memory ceilings or a benchmark. Multiplying
sample RSS by W is not demonstrated container memory. Keep the current candidate while requesting review of
whether the persistent supervised alternative is worth its added protocol complexity. Do not weaken deadlines,
ownership or consumer idempotency to reduce overhead.

## PostgreSQL coordination hold and task status

The user explicitly answered **Keep PostgreSQL execution pending coordination** to the required exclusive M0-14
host window. This supersedes immediate Phase C execution. No database/broker/container was started, no image
pulled, no native/shared fixture accessed, and no replacement resource/budget expansion occurred. There are no
new fixture resources to clean up. Proposed future budget remains one owned PostgreSQL instance (1 CPU, 512MiB,
256MiB tmpfs), test process (1 CPU, 256MiB), ephemeral loopback port/unique identity and <=10 minutes wall time.
A future authorized runner must retain diagnostics and verify cleanup; this checkpoint does not claim it ran.
Kafka fixture execution remains unauthorized.

All eleven PostgreSQL tests compile and SKIP, including the two new regressions. Existing ordered-failure tests
now inject fixture corruption before preflight instead of illegally quarantining an unresolved dispatch; successful
completion fixtures explicitly reserve dispatch first. The tests preserve their intended ordering/rollback scope.
SQL/driver/lock behavior remains unproven. Task 1.3 stays unchecked: **3/13**, not 4/13. Tasks 2.1–3.3 remain blocked
on reviewed M0-14 integration and separate authorization. No Gate 2, merge, bypass, archive or deployment.

## Commands/results and failures

- Baseline `(cd pkg && GOTOOLCHAIN=go1.25.8 go test ./... && GOTOOLCHAIN=go1.25.8 go vet ./...)`: PASS.
- Final `(cd pkg && GOTOOLCHAIN=go1.25.8 go test ./...)`: PASS; eleven integration tests SKIP.
- Final `(cd pkg && GOTOOLCHAIN=go1.25.8 go test -race -count=1 -json ./... > /tmp/m113-continuation-race.json)`:
  PASS; 53 top-level tests, 25 in outbox including helper entry point, eleven PostgreSQL SKIP, zero failures.
- Final `(cd pkg && GOTOOLCHAIN=go1.25.8 go vet ./...)`: PASS.
- `OPENSPEC_TELEMETRY=0 openspec validate fix-outbox-relay-delivery --strict --no-interactive`: PASS.
- `OPENSPEC_TELEMETRY=0 openspec validate --all --strict --no-interactive`: 12 items PASS, zero failures;
  existing long-text/config-shape notices do not authorize relaxing requirements; shared config unchanged.
- `python3 openspec/changes/fix-outbox-relay-delivery/checkpoint-check.py`: links/tables, 36 mapped scenarios,
  3/13 task checks, 10 direct/15 protected dependencies, zero pkg/outbox intersection and bounded scope PASS.
- `git diff --check`, `git diff --cached --check`: whitespace PASS before commit.

Initial TestSchedulerIndependentSlotsAndBacklog failed (fast slot slept after one completion): the new helper
incorrectly returned worked=false. Corrected it to report claimed work; final unit/race tests PASS. This is
recorded as a caught implementation regression, not omitted or represented as passing baseline evidence.
The documentation checker also caught an incorrect relative ADR link; corrected before final validation.
No PostgreSQL failure diagnostics exist because execution is held. Full make test, native acceptance, benchmark,
Kafka, cutover, deployment and Azure operations were not run locally under this bounded authorization.

## Integration refresh and final review boundary

PR #84 OPEN at 0a3ca4429c68e9a7ca66409125f09b90502879e2, inspected as committed Git objects only.
`git diff --stat 8af49e2406530d5522af4c500427d20924126884..0a3ca4429c68e9a7ca66409125f09b90502879e2 -- pkg services/submission workers/judge`
is empty; full intersection remains 10 future overlaps / 15 protected dependencies. No member runtime/worktree,
service wiring/migration, module manifest, judge contract, event inventory, accepted ADR or main spec was edited.
M1-06 retains actual schema/type/key/lane/representation ownership; M0-14 retains correlation, AttemptID and metric
identity/freshness. Real producer/observer integration and operator metric interpretation remain owner handoffs.

Exact continuation commit and CI are recorded in PR #89 and the final response after push. Normal repository CI
is not evidence for new opt-in PostgreSQL tests or actual Kafka performance. Stop for independent review with
Phase C coordination pending; no fixture execution or later implementation is implied by CI success.
