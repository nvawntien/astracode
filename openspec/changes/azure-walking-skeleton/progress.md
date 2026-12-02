# progress.md — azure-walking-skeleton

<!-- Template: docs/process/templates/progress.md. Keep under 40 lines. -->

## Verified state

- **11/15 complete.** Branch `feature/m013-s2-acceptance`, draft PR #80. S3 acceptance and its explicit failures/deferred items are unchanged.
- Canonical source `a72fb5b`, bundle `7c6b2602…`, executor `203df472…` are unchanged. No successor publication or image rebuild.
- S2 retained disk and **Auth=1, Problem=1, Submission=1** histories verified before and after the App recovery reboot. No migration replay.
- Actual boot logs exposed a multi-user/cloud-final dependency cycle. Removed only cyclic unit edges; actual unit verification passed. Both nodes and all four backing stores became Ready.
- Public-CA HTTPS for `staging.astracode.app` verified with operator mTLS: admission-closed HTTP 403, valid server trust; missing client certificate rejected. This is **not application readiness**.
- Both VMs independently observed **deallocated** after the expired session. Azure records both deallocation successes at **2026-12-02T13:00:34Z**. Both pipeline flags read back **false**.

## Current failure

- Native `46866288223` failed fixture binding: a new approved recovery still had its predecessor as in-flight owner. The helper now waits for its exact run to be running and own the operation; authorization remains strict.
- Native `46869968089` also **FAILED**. Its installed helper hash was `6cf02a76…`; the service ran from **11:19:19 to 11:20:45 UTC**, then raised `APIStatus` at `bootstrap_fixture.py:93` before either fixture output file existed. `app_rollout.py:204` and the missing guest result are downstream failures.
- The rejected HTTP status was not retained by the old diagnostic. Captured Envoy extraction returned no matching API observations; this does not prove which HTTP layer rejected the request. Do not claim a specific status or completed fix.
- Added non-disclosing method/path/status logging and numeric HTTP error reporting to the existing helper. These diagnostics are **not yet installed/live-verified**. No timeout, validation, migration or admission relaxation.

## Validation and safety

- Local **55 lifecycle tests**, full `make test`, and prior 11 host/rendered/mock-Terraform checks passed. Exact-head CI/rehearsal/OpenSpec for `1840b46` passed; the newer diagnostic checkpoint needs its own hosted results.
- Owner authorized the December 2 window and one intra-session restart after premature operator CLI-timeout cleanup. That exception is **not normal off-time acceptance**.
- The **12:30 cleanup deadline was missed**. Session work resumed after the cutoff; actual deallocation was 13:00:34. The incremental compute cap is not claimed verified.
- Final restoration is blocked by backend HTTP 403. The changed operator egress was verified and only the S4 state-account operator rule replaced under existing authorization; backup/default-deny/Entra/RBAC preserved. Both approved operator identities match the S4 tenant and configured state principals, but data-plane access still fails.
- Temporary App operator `/32` HTTPS and 13:00 Azure schedules have **not yet been restored**. Guarded restoration plans failed before apply. Guest temporary window is expired; failed operation remains retained, with no clean-drain claim.

## Next action

- Restore operator state connectivity, then complete the already-authorized access/schedule restoration and verify retained state/no drift.
- Keep S2 off until cleanup is verified. The owner now authorizes one fresh December 2 fixture-only session with an explicit off-time exception: 17:00 cutoff, cleanup by 16:30, USD 0.60 additional-compute cap. Preserve 12 hours off after its final deallocation.
- Install the helper diagnostics, inspect the actual rejected HTTP step, correct only that proven fixture failure, then recover the exact retained operation through native approval and pass six smoke paths. Do not repeat migrations or clear the journal.
- Keep both flags false, PR #80 draft, S3 and production untouched. [Actual commands and failures](../../../docs/evidence/m0-13-phase-a.md#december-2-fixture-recovery-correction).
