# Foundation Gate 2 focused corrections — R09–R11

Independent review **REQUEST CHANGES** at `83bea89e4ce665e4c3da39a97599ce6cb419320d`, supplied by the Orchestrator.
This authorizes focused corrections only, not Gate2 approval, other child Apply or a new resource window.
Base develop remains `0855e6bb8cf66af1484294952048c0170c427dc7`; frozen REST r1, 14 event types/six cohorts,
Accepted ADRs, eight-child topology and all43 non-Foundation tasks are unchanged. F-READY remains unpublished.

## R09 — Corrective schema prepared; actual SQL acceptance pending

[Goose00002](../../../../../services/notification/migrations/00002_enforce_authoritative_bindings.sql) adds NULL-safe
CASE/IS TRUE grant/launch checks, authoritative composite grant/outcome/deadline identities, winning in-app effect
binding and exact fact/alias/channel/recipient target validation with deferred reverse rechecks. Runtime version2.
Original00001 is byte-identical (`e8129b378aadc48d6f7e960ad646d4e5526033ea14884967b167941337d0ea4a`).
No protocol/ADR change. [Prepared SQL reproductions/cases](sql-reproductions.md) include valid no-grant states,
NULL-bearing negatives, wrong grants/revisions/channels/targets and valid deferred transaction orderings.

The historical [SQL receipt](owning-sql.json), original source and [raw logs/measurement audit](historical-sql-1d3f883/README.md)
remain unchanged evidence for source `1d3f8835b0936c28ca100489fd1b678a68f7d393`. They do **not** accept changed bytes.
New schema/harness SQL acceptance is PENDING separately authorized execution. Ordinary SQL skips are not PASS.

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

## R11 — Supervisor hardened; new measured run pending

Every supported entrypoint uses one five-minute supervisor including preflight and reserved30s cleanup.
Inherited enrollment/state is rejected; generic dispatcher requires exclusive Notification selection before any
engine/build operation. Name/owner/source intent is fsync'd before create/start; one local 1CPU/512MiB/tmpfs-only
container is inspected, never auto-retried. Cleanup result is independent from test outcome, using owned identity
and separately verified absence. Uncertain create/absence is not fabricated proof. New receipts include actual
UTC/monotonic duration, observed resources, image/source/identity, test and cleanup outcomes, even on failure.
SIGKILL/host/daemon failure can prevent cleanup; retained intent enables explicit owner recovery, not auto-retry.
Twelve fake-runner tests start no container. Original logs lack whole-window elapsed/resource inspection; no
measurements were reconstructed. A new bounded resource request is pending; the old authorization is consumed.

## Verification executed on the correction tree

| Command | Actual result |
|---|---|
| `GOTOOLCHAIN=go1.25.8 NOTIFICATION_CHECK_VENV=/tmp/m110-r07-final-venv make test-quick` | PASS |
| Same environment `make test` | PASS: module test/vet/race,627 website tests/build,Compose,OpenSpec. Full run had69 validator tests before two additional dispatcher safety cases; final isolated suite rerun below covers71 |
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

F01/F03/F05/F06 remain accepted; F02/F04/F07/F08/F09 reopened, **4/9**. Original task evidence retained in task
history. A scoped REQUEST_CHANGES transition records actual review authority, not independent Gate2 approval.
New owning SQL success and reviewed shared delivery wiring are prerequisites for reaccepting the affected tasks.
Request focused independent Gate2 re-review of corrections and exact platform/resource dependencies, not approval
of unexecuted SQL/staging. No merge/archive/deployment/activation or non-Foundation implementation occurred.

## New bounded resource authorization

After reviewing the concrete correction scope, the Orchestrator answered **“Authorize one bounded local run”**
to the new Notification-only fixture request: one container,1CPU,512MiB,five minutes including cleanup,
temporary database/roles,tmpfs,no host volume/remote DB/Azure and no automatic retry. This is actual user
instruction, not fabricated owner/GitHub review. Commit the source before running; record that source and
actual independent test/cleanup measurements separately. This grants exactly one new run, not recurring CI use.
Execution/result is not inferred from this authorization. The old run and missing measurements remain historical.
