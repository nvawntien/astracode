# progress.md — observability-baseline

## Verified state
- **7/8 accepted; Task 6.2 OPEN.** No canonical S2 acceptance, 8/8, or archive.
- Current develop base: `9b3c1f7c8d50c3232a1ebafde2b6aee426d8beb6`; this branch contains only the offline Task 6.2 recovery preflight.
- Accepted C source `55d867396df0a3d3a1d5d6f961d7ed1f860d9214` and V2 bundle `sha256:21ed38e2b8d33414d1edabed2b19f3bc169e4f69ead6fdcae486d436da1bdb6e` unchanged. Canonical B is published and reader-compatible at schema1/2/1 but not runtime verified.
- Task 6.1 remains accepted. Prior failed and deferred M0-13/S2-FU obligations and all accepted evidence remain preserved.

## Last session
- **Goal:** Join three read-only B/lifecycle, database, and host investigations; correct the concrete certificate maintenance failure path; prepare the next bounded session without Azure mutation.
- **Changed:** Added `docs/evidence/m0-14-delivery-recovery/guest_maintenance.py`, its synthetic executable tests, and `next-session-preflight.md`; appended the dated finding to `docs/evidence/m0-14-delivery-recovery.md`.
- **Evidence:** `python3 -B docs/evidence/m0-14-delivery-recovery/test_guest_maintenance.py` → 12 tests PASS; synthetic OpenSSL certificates and fake kubectl/systemctl only. The generated Azure shell payload passes `bash -n` and executed locally against fixtures. AST parse, `openspec validate observability-baseline --type change --strict`, and staged `git diff --check` exit0. Outputs are retained in `m014-next-session-validation.json` and sibling logs.
- **B finding:** Workflow `48346408797` passed Judge group-empty and Submission scale-to-zero, then failed the protected Submission stop confirmation with a generic `RecoveryRequired`. Stale observation versus epoch mismatch remains unproven. Saved schema histories were1/1/1, no B migration UID/Job/fences. No DB defect is established.
- **Host finding:** the one-off Judge payload lacked `import tempfile`; the prior App payload had a stale Judge key digest and left active units stopped. Resulting Dec10 client certificates are expired; five session CSRs and private kubeconfig backups require guest-side identity checks before cleanup.
- **Cutoff:** the Dec10 10:22:34.966Z hard cutoff was exceeded; actual deallocation completed at11:00:56.609Z and11:00:58.099Z. This execution-control failure is preserved. It is not clean application drain.
- **Current delivery gate:** read-only Azure CLI context check at13:08:16.213984Z showed an enabled AzureCloud context but zero visible Astra VMs. Target subscription/resource visibility, Activity Log, current continuous off-time, schedule and Guest Agent state remain unverified. No Azure mutation or startup occurred; restore the existing authorized target context before issuing the consolidated exact-session request.

## Broken or unverified
- No fresh Azure/VM/Activity Log/schedule/guest read was performed in this offline turn. Saved deallocation and readiness evidence is historical only.
- Exact current Journal, operation, owner histories/fences, migration Job/Pod/CRI, storage, readers, certificates, CSRs/backups, NSG/source and protected settings must be re-read before action.
- Guest utility tests do not prove real guest dependencies, signer behavior, API permissions, service health, B/C deployment, interactive Grafana acceptance,900-second observations, normal drain, or billing.

## Next action
- Submit one consolidated, exact-source S2 authorization request after reviewing the committed offline package and fresh off-time/activity state. Do not start, mutate Azure, deploy, or change flags before that decision.
- In the authorized session: Guest Agent readiness and read-only probes; safely reconcile retained credentials and Journal; establish fresh scoped clients/observations; recover the exact failed B operation; honor any complete sealed forward proof; verify B; deploy unchanged C; run unchanged Task 6.2 acceptance; normal drain and independent deallocation inside the bound.

## Notes for the reviewer
- Primary detail: `docs/evidence/m0-14-delivery-recovery/next-session-preflight.md`.
- No changes to production readers, release/source manifests, canonical artifacts, admission, schemas, Journal state, Azure resources, or accepted monitoring implementation.
- Keep progress7/8 until actual canonical staging acceptance passes; synchronize and archive only then.
