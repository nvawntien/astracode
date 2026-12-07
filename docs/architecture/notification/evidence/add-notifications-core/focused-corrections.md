# Foundation Gate 2 focused corrections — R09–R11

Independent review **REQUEST CHANGES** at `83bea89e4ce665e4c3da39a97599ce6cb419320d`, supplied by the Orchestrator.
This authorizes focused corrections only, not Gate2 approval, other child Apply or a new resource window.
Base develop remains `0855e6bb8cf66af1484294952048c0170c427dc7`; frozen REST r1, 14 event types/six cohorts,
Accepted ADRs, eight-child topology and all43 non-Foundation tasks are unchanged. F-READY remains unpublished.

## R09 — Corrective schema and new owning SQL acceptance passed

[Goose00002](../../../../../services/notification/migrations/00002_enforce_authoritative_bindings.sql) adds NULL-safe
CASE/IS TRUE grant/launch checks, authoritative composite grant/outcome/deadline identities, winning in-app effect
binding and exact fact/alias/channel/recipient target validation with deferred reverse rechecks. Runtime version2.
Original00001 is byte-identical (`e8129b378aadc48d6f7e960ad646d4e5526033ea14884967b167941337d0ea4a`).
No protocol/ADR change. [Prepared SQL reproductions/cases](sql-reproductions.md) include valid no-grant states,
NULL-bearing negatives, wrong grants/revisions/channels/targets and valid deferred transaction orderings.

The historical [SQL receipt](owning-sql.json), original source and [raw logs/measurement audit](historical-sql-1d3f883/README.md)
remain unchanged evidence for source `1d3f8835b0936c28ca100489fd1b678a68f7d393`. They do **not** accept changed bytes.
The newly authorized run passed at df327d26828dee69b9206d44ab3bd3ea1ae5343c; see
[corrected owning SQL receipt](owning-sql-corrected.json). Ordinary SQL skips are not PASS.

## R10 — Self-owned packaging prepared; shared delivery extension blocked

[Bounded staging extension](../../delivery/README.md) identifies the exact necessary release/platform approval:
Notification image in immutable release inventories/protected checks, fourth managed owner/catalog/migration path,
strict managed runtime-role verification, existing writer-fenced migration-before-start/launch guards, staging-only
workload/secret/network configuration, Notification-specific smoke/rollback evidence. Current six images cannot
verify it. No shared release/infra/CI configuration is changed. No unmanaged alternative deployment path.

The self-owned Dockerfile pins Go1.25.8 base identity; scratch/nonroot packaging, trust store and read-only
health/schema exec probe are prepared. Offline repeated binaries match. OCI image build, shared wiring and real
staged no-effects acceptance are **not executed**. Platform/release extension authorization is required before
implementing the affected shared contract. Normal Foundation staging/archive/F-READY obligations remain intact.

## R11 — Supervisor hardened; measured local run passed

Every supported entrypoint uses one five-minute supervisor including preflight and reserved30s cleanup.
Inherited enrollment/state is rejected; generic dispatcher requires exclusive Notification selection before any
engine/build operation. Name/owner/source intent is fsync'd before create/start; one local 1CPU/512MiB/tmpfs-only
container is inspected, never auto-retried. Cleanup result is independent from test outcome, using owned identity
and separately verified absence. Uncertain create/absence is not fabricated proof. New receipts include actual
UTC/monotonic duration, observed resources, image/source/identity, test and cleanup outcomes, even on failure.
SIGKILL/host/daemon failure can prevent cleanup; retained intent enables explicit owner recovery, not auto-retry.
Twelve fake-runner tests start no container. Original logs lack whole-window elapsed/resource inspection; no
measurements were reconstructed. The fresh authorized run passed in14.813992s, with observed1CPU/512MiB/tmpfs configuration and independently
verified removal. Both one-run authorizations are now consumed; no further automatic run is permitted.

## Verification executed on the correction tree

| Command | Actual result |
|---|---|
| `GOTOOLCHAIN=go1.25.8 NOTIFICATION_CHECK_VENV=/tmp/m110-r07-final-venv make test-quick` | PASS |
| Same environment `make test` | PASS: module test/vet/race,627 website tests/build,Compose,OpenSpec. Final full rerun includes all71 validator tests |
| `GOTOOLCHAIN=go1.25.8 go test -race ./services/notification/...` | PASS; owning SQL cases SKIPPED without resource enrollment |
| `GOTOOLCHAIN=go1.25.8 make test-notification-unit SLICE=inbox` (also moderation/realtime) | All three PASS |
| `NOTIFICATION_CHECK_VENV=/tmp/m110-r07-final-venv make test-notification-contracts` | Locked API40 examples/14 cases;71 validator tests (including12 supervisor and official archive repository cases), native descriptor/codegen checks,206 event tests + archive1/1 PASS |
| `/tmp/m110-r07-final-venv/bin/python scripts/notification/check-packaging.py` | PASS static package/candidate checks and repeated CGO0 linux/amd64 server/probe binary equality; no OCI build |
| `/tmp/m110-foundation-tools/goose -dir services/notification/migrations validate` | PASS annotation validation only; not SQL execution |
| `openspec validate --all --strict` | 21/21 PASS |
| `bash -n scripts/test-postgres-integration.sh scripts/test-notification-postgres.sh`; Python compilation; `git diff --check` | PASS |
| Permanent validator Markdown links/heading anchors, accepted artifact hashes and task/dependency accounting | PASS; includes archived Foundation path simulation |

Initial isolated archive test caught a new active-Foundation documentation link; relocating the proposed delivery
packet to permanent documentation fixed it. No active change was archived. Existing Next img/hook/unused notices,
OpenSpec scalar/long-requirement notices and local Node25 versus CI22 remain non-failing. Exact pushed-source CI
is verified in the PR discussion; no self-referential SHA or invented hosted receipt is committed here.

## Acceptance accounting and next gates

F01/F03/F05/F06 remain accepted; F02/F04/F07 reaccepted against the fresh SQL receipt, **7/9**.
F08/F09 remain pending focused shared delivery-path review/implementation. Original task evidence retained in task
history. A scoped REQUEST_CHANGES transition records actual review authority, not independent Gate2 approval.
New owning SQL success reaccepts F02/F04/F07; reviewed shared delivery wiring remains a prerequisite for F08/F09.
Request focused independent Gate2 re-review of R09/R11 corrections and the exact R10 platform dependency,
not approval of unexecuted staging. No merge/archive/deployment/activation or non-Foundation implementation occurred.

## New bounded resource authorization

After reviewing the concrete correction scope, the Orchestrator answered **“Authorize one bounded local run”**
to the new Notification-only fixture request: one container,1CPU,512MiB,five minutes including cleanup,
temporary database/roles,tmpfs,no host volume/remote DB/Azure and no automatic retry. This is actual user
instruction, not fabricated owner/GitHub review. Commit the source before running; record that source and
actual independent test/cleanup measurements separately. This grants exactly one new run, not recurring CI use.
Execution/result is not inferred from this authorization. The old run and missing measurements remain historical.

## Actual newly authorized result

Source `df327d26828dee69b9206d44ab3bd3ea1ae5343c`; start2026-12-06T16:53:45.318643Z,
finish2026-12-06T16:54:00.132556Z, monotonic total14.813992s including cleanup (<300s).
[Full receipt](owning-sql-corrected.json) preserves source file hashes, observed NanoCpus1000000000,
Memory/MemorySwap536870912, tmpfs268435456/no binds,128pids/64MiBshm, exact image and named owner identity.
All four real suites PASS, including the NULL/identity/effect negatives and valid states; Goose up/down/reapply
and11-table catalog PASS. Removal and independent absence verification PASS regardless of test result.
No retry or second new fixture was started. Sanitized original test logs are stored losslessly in the receipt.
The old historical logs/receipt remain unchanged; the new result is not proof of staging or downstream features.

The Orchestrator explicitly selected R10 **Review this dependency first**. Shared delivery wiring remains
unauthorized pending focused independent scope review; the detailed delivery packet is part of draftPR95.

## Resume authority and source extension

The Orchestrator subsequently supplied independent R09/R11 PASS and R10 bounded scope PASS at b058120,
and explicitly authorized R10 source implementation under F08/F09. This supersedes the earlier pending-scope
disposition without rewriting its historical review. The old two PostgreSQL windows remain consumed; no
new SQL fixture is authorized. Unchanged schema2 constraint bytes retain their actual receipt; new managed
role/TLS and framework behavior require their own runtime proof, not inference from that historical run.

The Orchestrator approved limited DEV-READY; the committed approval-containing baseline ba3a36e has actual
21-success/3-skip CI and the helper verifies ancestry/pins/CI. Member Gate1/Apply and no premature lifecycle
progress remain enforced. R10 does not change frozen schema2/REST r1/shared interfaces.

At the Orchestrator's request, no local build/test/fixture was started from READY13:12:12 UTC through
13:22:12 UTC on2026-12-07, reserving that window for M0-14. Read/edit only; no conflicting task remained.

## R10 new resource authorization

The Orchestrator explicitly authorized exactly one new local run with SLICE=managed, using the existing
resource supervisor: one container,1vCPU,512MiB,five minutes including cleanup,tmpfs-only temporary owning
data/roles,no persistent host DB volume,remote DB,Azure or deployment,no retry/limit increase. Commit and
record source/hashes before execution; verify host capacity and coordinate other workstreams first.
Run only the new managed-role/grant/privilege-isolation cases; do not rerun R09 suites. Preserve diagnostics
and request separate authorization if it fails. The earlier two SQL receipts remain historical and unchanged.
Execution and result are not inferred from this authorization. DEV-READY handoff proceeds independently.

## R10 managed run1 — failed, cleaned, no retry

Actual source a9a5ab7351f4deed1c694c699c80d81974655ed9 failed the valid-grants case in25.124661s.
Observed1CPU/512MiB/tmpfs; removal and independent absence verification passed. Full preflight, artifact hashes,
measurements and exact sanitized diagnostics are preserved in managed-sql-run-1.json. Negative cases are not
counted as acceptance because the positive case failed. No retry was started; this authorization is consumed.

Offline PostgreSQL15 source inspection found that aclexplode calls check_acl, which rejects non-one-dimensional
ACL arrays. The new query incorrectly replaced absent column ACLs with '{}'::aclitem[], a zero-dimensional
array. The correction leaves NULL column ACLs to the strict set-returning function and uses the documented
lowercase 's' sequence ACL-default code. The first run's wrapper suppressed the underlying SQLSTATE, so no
missing engine diagnostic is reconstructed. The corrected live test now distinguishes unavailable SQL
evidence from a genuine denial and refuses to count such errors as negative acceptance. New actual SQL
verification remains pending a separately authorized run. No existing role privilege check is weakened.

References: https://github.com/postgres/postgres/blob/REL_15_STABLE/src/backend/utils/adt/acl.c
and https://www.postgresql.org/docs/15/functions-info.html . pglast8.9 parser validation passed but does
not establish PostgreSQL15 execution or role correctness. DEV-READY remains unaffected at ba3a36e.
