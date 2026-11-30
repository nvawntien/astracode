# progress.md — azure-walking-skeleton

<!-- Template: docs/process/templates/progress.md. Keep under 40 lines. -->

## Verified state

- **11/15 complete.** Task 2.4 closes only under the explicit November 30 bounded S3 acceptance; Task 2.3 is unchanged. PR #73 merged into `develop`; continuation branch `feature/m013-s2-acceptance`. [Acceptance matrix](../../../docs/evidence/m0-13-phase-a.md#november-30-task-24-read-only-acceptance)
- Exact A `55b6170`, B `d3bf44a`, six functional smoke paths, native runs `46368643456` / `46372139907` / `46372924994`, **110.8-second rollback**, sandbox/IMDS/admission/RBAC and stale-authorization results remain accepted. No artifact rebuilt.
- Independent `.acc1` readback **2026-11-30 10:35 UTC**: both VMs deallocated, native 18:30 schedules enabled, original VM/NIC/App disk retained. Remote state **42 instances**, original lineage/IDs/serial; Blob lease available; existing no-drift evidence reused.
- Both flags false, deliveries terminal, prior grants expired, no new grants or Task 2.4 guest execution. Retained 08:02:42 guest proof confirms tester closed, normal 07:00–18:30 policy and no active migration/in-flight mutation. Journal remains `draining`, not clean-drain proof.
- Both December 1 17:00–18:45 UTC and December 2 07:00–07:45 UTC sessions **CANCELLED**, unused authority **REVOKED**, USD 1 allowance **WITHDRAWN**. Existing private approval record against digest `261c1451e86c7f9d8b64f2d2391fb453707d384d3073ea46140e8c26d4aec22f` records cancellation. No extra compute, Terraform apply, IAM change, deletion or S2/production mutation.
- Reused actual 13 h 18 min off-time; Azure platform sizing, cost USD 1.649103, ledger USD 100 / estimated after pending USD 98.35, credit expiry 2027-11-26T11:33:57Z and correct USD 20 budget at 50/80/100%. Observations and billing delays are retained in evidence.

## Last session

- Owner-provided targeted ChatGPT approval binds PR #73 `fc307140` and PR #78 `b51c917`. Owner explicitly used authorized merge bypass: #73 → develop `a72fb5b` at 13:12:37 UTC; #78 → main `e8f4c19` at 13:13:00 UTC, November 30. Both GitHub review lists are empty: **no independent GitHub human approval is claimed**. [Exception record](../../../docs/evidence/m0-13-phase-a.md#november-30-owner-merge-exception-and-protected-caller-synchronization)
- Owner-authorized S2 preparation applied through the unchanged reviewed guard using `.acc4` and exact plan SHA-256 `0220459dc834e81b8da7c0e9668ec6b820c492d82bef2ea23fcc943348d64f0f`: **31 additions, 0 changes, 0 destroys**. Before apply, verified resource/IAM scope, subscription/tenant, backend, private inputs and identical fresh plan. The pre-existing empty initialized state had matching lineage/serial; local backend CLI authentication was made explicit without changing the saved plan.
- **2026-11-30 12:59:29 UTC** live readback: 31 managed instances, original S2 lineage, no VMs/schedules, 64-GiB unattached retained disk, private vault/endpoint/DNS, exact NSGs/associations, enforced VM-name policy and correct USD 80 budget/recipient/50–80–100% thresholds. Emergency read/deallocate assignment matches; staged identities have no active role grants. Follow-up plan exit 0 / no changes. [Evidence](../../../docs/evidence/m0-13-phase-a.md#november-30-s2-preparation-only-apply)
- PR #79 exact head `474b7b3` received targeted ChatGPT approval and a separate owner bypass exception. CI completed 13:23:40 UTC; owner merged at 13:23:56 as `28ff641`, before the agent’s open-PR guard. No independent GitHub human approval. The develop caller now matches reviewed main byte-for-byte.
- Initial probe `46428227349` cancelled with zero jobs when missing native reviewers were discovered. Separately authorized Environment correction now requires nvawntien/bmngxn, permits self-review, prohibits admin bypass and preserves branch policies, variables and secret metadata.
- **Protected run `46428688345` passed:** real develop publisher exchange and existing receipt GET, actual `GITHUB_TOKEN` pull of the approved immutable amd64 MinIO image. Native approval was explicitly owner-authorized nvawntien self-review. No receipt writes, image execution or publication. [Evidence](../../../docs/evidence/m0-13-phase-a.md#november-30-protected-develop-federation-and-canonical-minio-retrieval)
- Full local checks/strict OpenSpec and corrected hosted CI passed; hosted logs confirm 17 policy, 3 delivery and 50 lifecycle tests. Optional S3 rehearsal skipped, not accepted as live evidence. Both pipeline flags remain false; no additional Azure, IAM, public DNS, startup, deployment or S3 operation.
- Private consolidated S2 proposal prepared: compute preview (5 additions/1 update), S4 App reader (1 addition), runtime secret readers (5 additions), zero destroys; all unapplied. Subsequent App delivery, promotion federation, protected runtime, DNS/TLS and activation remain proposed. Progress **11/15**.

## Failed and deferred acceptance

- Recreation **FAILED: 27.812 hours** against two hours. Forced mid-DDL interruption and destructive App replacement remain **DEFERRED, NOT PASSED**; Task 2.3 is not reopened.
- Seven Task 2.4 items are **DEFERRED, NOT PASSED**: guest metrics; actual native cutoff; native notification receipt; active-work clean drain at cutoff; controlled partial cleanup; additional retained-data startup; actual budget notification delivery. [Risks and required future checks](design.md#deferred-acceptance-follow-ups)
- These seven no longer block bounded S3 closure. Corresponding S2 and final M0-13 acceptance remain required. Provisional S2 sizes/concurrency 1 are not production-capacity or benchmark acceptance; standing resources still estimate USD 29.30/month while off.

## Gate 2 and next action

- All three completed merges used explicit owner exceptions after independent ChatGPT technical approvals; no independent GitHub human approval is claimed and no standing future bypass is granted. Preserve the native Environment rule and actual self-review evidence separately.
- Present the consolidated S2 proposal for owner approval. Keep the actual first M0-13 merge as inclusive publication bound; use its original push run for the first receipt, then obtain explicit executor binding before successors or workload admission. Refresh dependent plans against current state; compute requires fresh bounded authority in 07:00–11:00 UTC. No further apply, IAM/DNS change, startup or activation is authorized. Tasks 3.1–3.4 remain unchecked.
