# Future healthy-broker feasibility experiment — not execution authorization

Keep the current reviewed per-publication supervised Sarama candidate at 8e13b47. This plan measures it; it does
not reopen I01–I04, introduce a persistent sender, change runtime packaging or start a Kafka fixture. PostgreSQL's
separately conditional one-run authorization does not authorize this experiment or any resource reuse.

## Question and comparison inputs

Measure how much of delivery time/cost comes from helper startup, IPC, healthy Kafka client initialization,
metadata/authentication, acknowledgement, transport Close and reaping. Compare offered publication rates with
observed completions, queue growth/drain, parent/helper resource peaks and clean lifecycle bounds.

Authoritative NFRs remain those in reviewed develop eff1bd4 until PR #91 merges. The Orchestrator approved the
1,395-contest-submission planning hypotheses, but normal GitHub acceptance is pending. Use them only as labelled
sensitivity input before merge; later bind the report to the actual merged workload document SHA. They never
constitute measured throughput, sustainable capacity or Contest acceptance. Independent outbox tests do not wait
for that product PR. Legacy NFR-C01 coverage is not silently waived by this component experiment.

| Planning input at 1× | Official + assumed practice submissions/s | Existing job publications/s | Synthetic job + one dual-version fact publications/s |
|---|---|---|---|
| Contest middle | 0.29 | 0.29 | 0.87 |
| Sustained final | 0.54 | 0.54 | 1.62 |
| One 10s final-window burst | 2.04 | 2.04 | 6.12 |

The synthetic multiplicity (one additional fact, two representations, one destination) is a sensitivity case,
not M1-06's approved inventory. M1-06 retains actual schemas/mappings/representation/destination ownership. Worker
result messages and other owning relays contribute separate broker demand. Custom runs consume Judge resources
but do not create current official judge-job publications; this sender-only fixture cannot establish C06.
Do not call 5 submissions/s a launch requirement or equate broker messages, submissions and publications.

## Preconditions for a separately reviewed experiment

- Explicit later authorization for one independently named Kafka experiment, resource ceilings, wall-clock window,
  target identity, diagnostics and cleanup. No broker execution is authorized now; no shared/native/M0-14 fixture.
- Reviewed immutable test/helper binary and separate disposable non-root packaging; no service/Dockerfile or
  production wiring change. Record Go 1.25.8, source/image/dependency digests and actual UID/init/reaper behavior.
- Pin an owning fixture topic/project/network/loopback port and use the reviewed broker security settings. Broker
  credentials only through the private pipe; no DB credentials, broad inherited environment/descriptors or secrets
  in reports. No privileged container, host-wide changes, Azure or managed endpoints.
- Preserve W=4, lease 120s, renewal 30s, send 30s, cleanup 5s, acknowledgement/idempotence settings and bounded
  claiming. This is not a parameter sweep or new architecture implementation. Adjustments require review.
- Use synthetic immutable payloads/keys and controlled topic partitions with all required representations mapped
  explicitly. No real user/code/testcase data and no competing M1-06 schema. Capture payload size and partition
  skew. A small representative payload is primary; 64KiB domain maximum is a separately budgeted follow-up.

## Minimal staged protocol and proposed budget

For review only, propose one isolated broker capped at 1 CPU/1GiB and one test-parent/helper group capped at
1 CPU/512MiB, max four child processes, no privileged settings, unique owned resources, and a hard **10-minute**
wall bound including startup, diagnostics and cleanup. These are proposed ceilings, not authorized expansion of
PostgreSQL's limits and not proof of sufficiency. No automatic replacement run on startup/test/resource failure.
A future owner must approve the broker image/configuration and actual process/container enforcement first.

1. Within 90s, start/verify only owned resources and broker health. Record empty-fixture identity, quotas, UID,
   open descriptors, baseline CPU/memory/PIDs, topic/partition settings and timestamp/clock domains. Failure aborts.
2. Budget 20s for a small fixed healthy-startup sample with fresh helpers/connections. Record the first launch
   separately from repeated launches on a warm host/broker. A broker already being warm does not mean client
   connections are reused: the candidate creates a client per publication. Do not run a persistent control sender.
3. Run two identical repetitions of one labelled synthetic-publication profile, each 180s: 60s at 0.87/s, 60s at
   1.62/s, 10s at 6.12/s replacing that interval's baseline, then 50s of no new arrivals for drain. Use a reproducible
   fractional-rate schedule with stated count rounding and seed. This shortened component screen is not a
   compressed 90-minute Contest acceptance run or a new sustained-capacity boundary.
4. Reserve up to 90s for aggregate diagnostics and owned-resource cleanup; hard stop at 600s even if earlier stages
   used their budgets. Verify process reaping, absence of residual owned containers/networks/volumes/listeners and
   preserve sanitized evidence. Never delete unrelated resources or start a replacement to improve the result.

Synthetic records can use the existing port model for scheduler input and a bounded receiver to reconcile real
broker receipts. Do not borrow a live database or mislabel that model as SQL evidence. Future harness/instrumentation
code needs its own bounded authorization; none is implemented here. No service integration or task 3.1 fault
campaign is included. Broker restart, network fault injection and integrated outage recovery remain later gates.

## Measurements and interpretation

- Capture monotonic phase timings: parent Send entry → process started → frame written → client construction
  start/end → transport Send start/end and observed ACK → Close end → reply receipt → reaped/slot free.
  Instrumentation must be bounded/sanitized; report instrumentation overhead and missing phases as unavailable.
- Record offered/scheduled/claimed/preflight-reserved/actually invoked/acknowledged/completed/uncertain counts with
  separate denominators. Broker receipts can include duplicates; immutable bytes/key/publication identity and
  aggregate first-progress order must survive. A reservation is not proof of invocation; an ACK is not a durable
  owning-store status write. This fixture alone cannot prove database completion semantics.
- Report healthy client initialization and end-to-end p50/p95/p99, helper-spawn/connection churn, parent and child
  CPU-time deltas, RSS/cgroup memory peaks, PIDs/FDs/socket peaks, active slots and reaping/cleanup durations.
  OS/cache/broker/network state and quotas must accompany results. Existing refused-endpoint test timings and
  instrumented test-binary RSS are not healthy-broker or production measurements.
- Plot time-aligned scheduled and completed publications, outstanding work, broker receipts and resource samples;
  show every phase and both repetitions, including failures and uncensored drain counts. No hidden drops, frame
  rewrites, widened deadlines, unbounded goroutines, over-capacity claims or premature slot reuse.
- If claimed/completed rates diverge, backlog persists, clean reaping fails, limits are hit or data is missing,
  report the failed/inconclusive screen. Retain diagnostics, clean owned resources and request independent review;
  do not weaken guarantees or claim a precise sustainable rate from a short screen.
- A successful screen supports a limited feasibility/cost decision for the candidate under this configuration.
  It does not establish full 1×/2×/5×/10× Contest NFRs, Judge/custom-run fairness, NFR-A03 completeness, actual VM
  sustainable capacity or runtime readiness. Full evidence still needs the appropriate integrated milestones and
  separately approved workloads/resources. A persistent sender is considered only if new evidence warrants a
  focused design review; it is not part of this experiment.

## Evidence to return

Exact source/image/config/workload hashes and approval/window identity, bounded command/exit history, phase
samples and aggregate reports, offered/receipt reconciliation, resource and generator qualification, lifecycle
violations or missing data, failure diagnostics, owned-resource cleanup proof and scope limitations. Preserve
existing historical benchmark/native evidence unchanged; append a new provenance record for this experiment.
