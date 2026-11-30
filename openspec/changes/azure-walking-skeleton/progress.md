# progress.md — azure-walking-skeleton

<!-- Template: docs/process/templates/progress.md. Keep under 40 lines. -->

## Verified state

- **11/15 complete.** Task 2.4 closes only under the explicit November 30 bounded S3 acceptance; Task 2.3 is unchanged. PR #73 merged into `develop`; follow-up branch `chore/m013-develop-caller`. [Acceptance matrix](../../../docs/evidence/m0-13-phase-a.md#november-30-task-24-read-only-acceptance)
- Exact A `55b6170`, B `d3bf44a`, six functional smoke paths, native runs `46368643456` / `46372139907` / `46372924994`, **110.8-second rollback**, sandbox/IMDS/admission/RBAC and stale-authorization results remain accepted. No artifact rebuilt.
- Independent `.acc1` readback **2026-11-30 10:35 UTC**: both VMs deallocated, native 18:30 schedules enabled, original VM/NIC/App disk retained. Remote state **42 instances**, original lineage/IDs/serial; Blob lease available; existing no-drift evidence reused.
- Both flags false, deliveries terminal, prior grants expired, no new grants or Task 2.4 guest execution. Retained 08:02:42 guest proof confirms tester closed, normal 07:00–18:30 policy and no active migration/in-flight mutation. Journal remains `draining`, not clean-drain proof.
- Both December 1 17:00–18:45 UTC and December 2 07:00–07:45 UTC sessions **CANCELLED**, unused authority **REVOKED**, USD 1 allowance **WITHDRAWN**. Existing private approval record against digest `261c1451e86c7f9d8b64f2d2391fb453707d384d3073ea46140e8c26d4aec22f` records cancellation. No extra compute, Terraform apply, IAM change, deletion or S2/production mutation.
- Reused actual 13 h 18 min off-time; Azure platform sizing, cost USD 1.649103, ledger USD 100 / estimated after pending USD 98.35, credit expiry 2027-11-26T11:33:57Z and correct USD 20 budget at 50/80/100%. Observations and billing delays are retained in evidence.

## Last session

- Owner-provided targeted ChatGPT approval binds PR #73 `fc307140` and PR #78 `b51c917`. Owner explicitly used authorized merge bypass: #73 → develop `a72fb5b` at 13:12:37 UTC; #78 → main `e8f4c19` at 13:13:00 UTC, November 30. Both GitHub review lists are empty: **no independent GitHub human approval is claimed**. [Exception record](../../../docs/evidence/m0-13-phase-a.md#november-30-owner-merge-exception-and-protected-caller-synchronization)
- Owner-authorized S2 preparation applied through the unchanged reviewed guard using `.acc4` and exact plan SHA-256 `0220459dc834e81b8da7c0e9668ec6b820c492d82bef2ea23fcc943348d64f0f`: **31 additions, 0 changes, 0 destroys**. Before apply, verified resource/IAM scope, subscription/tenant, backend, private inputs and identical fresh plan. The pre-existing empty initialized state had matching lineage/serial; local backend CLI authentication was made explicit without changing the saved plan.
- **2026-11-30 12:59:29 UTC** live readback: 31 managed instances, original S2 lineage, no VMs/schedules, 64-GiB unattached retained disk, private vault/endpoint/DNS, exact NSGs/associations, enforced VM-name policy and correct USD 80 budget/recipient/50–80–100% thresholds. Emergency read/deallocate assignment matches; staged identities have no active role grants. Follow-up plan exit 0 / no changes. [Evidence](../../../docs/evidence/m0-13-phase-a.md#november-30-s2-preparation-only-apply)
- MinIO's exact approved amd64 bytes and separate runtime PAT pull remain verified. Owner confirms private-package **Read-only Actions access** for `nvawntien/astracode`; actual workflow-token retrieval is **PENDING**. PR #78 delta `b51c9175b54ddca94c59f80649499c2c42bf8166` adds the check to the existing protected non-publishing probe with `packages: read`, isolated login cleanup and no container execution.
- Local `make test-quick`, full `make test`, strict OpenSpec, Terraform validate and 28 guarded-apply tests passed. Main-transition local 12 release-policy/11 receipt tests and actionlint passed; hosted CI `46422940900` passed with both suites actually executed. Hosted OpenSpec `46422941028` correctly skips absent main specifications, not a strict-validation pass.
- Both pipeline flags remain false; no VM, startup, active delivery grant, runtime secret/receipt grant, public DNS, pipeline activation or S3 operation. Confirmed S2 fixture/TLS inputs stay private and unbound to a live canonical release/database. Task 3.1 remains open; progress **11/15**.

## Failed and deferred acceptance

- Recreation **FAILED: 27.812 hours** against two hours. Forced mid-DDL interruption and destructive App replacement remain **DEFERRED, NOT PASSED**; Task 2.3 is not reopened.
- Seven Task 2.4 items are **DEFERRED, NOT PASSED**: guest metrics; actual native cutoff; native notification receipt; active-work clean drain at cutoff; controlled partial cleanup; additional retained-data startup; actual budget notification delivery. [Risks and required future checks](design.md#deferred-acceptance-follow-ups)
- These seven no longer block bounded S3 closure. Corresponding S2 and final M0-13 acceptance remain required. Provisional S2 sizes/concurrency 1 are not production-capacity or benchmark acceptance; standing resources still estimate USD 29.30/month while off.

## Gate 2 and next action

- Record the owner's completed-merge exception separately from the ChatGPT reviewer substitution; neither authorizes future bypasses. Synchronize the already-reviewed develop caller byte-for-byte from main through the protected PR process. No new technical review of unchanged code or S3 work is required.
- PR #79 CI exposed the old test forbidding every manual dispatch. Correct only that assertion to verify the approved constrained probe; caller bytes remain identical to main. Local 17 release-policy tests, receipt tests and actionlint pass. The owner’s separate #79 bypass requires passing checks; initial skipped rehearsal jobs are not acceptance evidence.
- After synchronization, execute the authorized non-publishing develop federation/MinIO probe with native Environment approval and both flags false. Actual workflow-token retrieval remains mandatory before compute. Prepare the consolidated S2 compute, scoped IAM, protected runtime, DNS/TLS and activation proposal; no additional apply, IAM/DNS change, startup or activation is authorized. Tasks 3.1–3.4 remain unchecked.
