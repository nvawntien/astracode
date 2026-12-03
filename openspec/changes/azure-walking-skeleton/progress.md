# progress.md — azure-walking-skeleton

<!-- Template: docs/process/templates/progress.md. Keep under 40 lines. -->

## Verified state

- **11/15 complete.** Branch `feature/m013-s2-acceptance`, draft PR #80. S3 accepted outcomes, failures and deferred items are unchanged.
- **Native S2 deployment succeeded:** [46919401952](https://github.com/nvawntien/astracode/actions/runs/46919401952), actual deployment/smoke job and tester admission passed **December 2, 15:53:29 UTC**. Uploaded protected artifact records `smoke: passed` and versions **Auth=1, Problem=1, Submission=1**.
- Exact canonical source `a72fb5ba40162e6bdba34276846125b90d73c131`, bundle `sha256:7c6b2602128242e68ab15f5e86e3017d5b1cf199090dcc5a5654e876cc612179`, executor `sha256:203df472ee2db09f46b1c8f90085e0bb52aa0c998565d7c84bb509c22d4f6f0e` preserved. No image rebuild or successor publication.
- All six actual smoke paths passed: sign-in, catalogue, Submission, Rejudge, SSE and Run Code. This is historical successful deployment, not current availability or independent promotion approval.
- Fixed fixture identifiers: usernames contained `@`, so Auth used email lookup and returned HTTP 401 despite valid password/role/flags. Protected tester/moderator and matching poller inputs now use stored emails; actual lookup check and subsequent native smoke passed.
- Earlier boot-unit cycle and recovery ownership fixes were installed and verified. Recovery quiesced the retained Submission candidate and used actual App kernel boots. Owning histories were preserved without migration replay.
- Both VMs currently independently verified **deallocated**. Azure records Judge **2026-12-02T17:00:36Z**, App **17:00:42Z**, matching native cutoff. Both pipeline flags currently **false**.

## December 3 backend and cleanup

- **Backend restored:** replaced only the stale state-operator entry with freshly verified egress under existing authority; WARP disconnected, other firewall rules/backup/default-deny/Entra/RBAC preserved. Blob exists `true`, remote state readable. Egress changed during verification; no extra IAM was introduced.
- Existing guard applied isolated cleanup plans: one App NSG update removing only temporary HTTPS, then two shutdown schedule updates restoring **11:00 UTC**, preserving notifications/VM bindings. No additions/destroys.
- Independent `.acc1` readback: both VMs **deallocated**, same VM/NIC/App disk identities; no startup since December 2 native deallocation. Both flags **false**. Normal private inputs **07:00–11:00**, tester list empty, no startup grant.
- Remote state: original lineage, **42 unchanged managed identities**, serial **24**. Normal-input drift plan **exit 0/no changes**; initialized Terraform validation passed. S4 reconciled-input plan also **exit 0/no changes**.
- Backend connectivity later oscillated with changing observed egress despite WARP disconnected; successful reads were followed by another plan 403. Stable operator egress is a next-session prerequisite; do not widen access.
- Guest normal-window restoration and explicit admission closure remain pending the next authorized startup before opening access; VMs were not started for configuration cleanup.
- Both earlier 12:30 and evening 16:30 cleanup targets were missed; evening native deallocation was at 17:00. Session compute-cap compliance remains unverified.

## Remaining acceptance and next action

- Phases 1–3 backend restoration, cloud cleanup and successful-deployment reconciliation are complete; both VMs remain off.
- Task 3.1 historical publication, federation, MinIO and executor evidence remains valid. Current workflows/protection/OIDC readback passed; legacy workflows disabled. Approved main-only promotion Environment and exact reader federation are configured with zero RBAC additions; live promotion exchange and reviewed main mapping remain open.
- Task 3.2 still needs member-facing browser-trusted HTTPS and actual member access, a fresh independently approved S2 delivery, and exact-release promotion eligibility. Prior self-review is deployment evidence only.
- No distinct approved canonical rollback target is identified. Tasks 3.3/3.4 retain their S2 lifecycle, sizing, costs/credits and actual notification gaps. No S3 waiver transfers to S2.
- Owner approved manifest `23a1ed41…`: **December 4 07:00–10:30 UTC**, USD 1 compute cap, exact existing pair/release, independent `bmngxn` approvals and owner browser verification. Keep compute off until then; recheck stable backend/off-time and issue fresh 25-minute grant.

## Validation

- Prior 55 lifecycle tests/full checks and hosted CI/rehearsal/OpenSpec at `d3ae853` passed. December 3 baseline `make test-quick` passed. December 3 full `make test`, strict OpenSpec, 28 guarded-apply regressions, Terraform validation and diff checks passed; OpenSpec/rehearsal passed at `460d7c2`, CI pending; this subsequent setup record needs its own hosted checks.
- [Existing evidence](../../../docs/evidence/m0-13-phase-a.md#december-3-s2-evidence-reconciliation-and-backend-recovery). Do not merge, archive or mark M0-13 complete.
