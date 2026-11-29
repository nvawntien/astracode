# progress.md — azure-walking-skeleton

<!-- Template: docs/process/templates/progress.md. Overwrite this file at the end of every session; keep it under 40 lines. -->

## Verified state

- Branch / worktree — `feature/azure-walking-skeleton`, [draft PR #73](https://github.com/nvawntien/astracode/pull/73).
- Tasks done — 9/15. S3 preparation is accepted. Task 2.3 remains open.
- Verification — Recovery: Terraform validate, 11 mock cases, 25 guarded-apply regressions, nine host fixtures, both cached Ubuntu renders and pinned Kubernetes schemas passed. Prior release and repository checks are retained. [Evidence](../../../docs/evidence/m0-13-phase-a.md#consolidated-s3-recovery-verification-ed-01-ed-02-ed-05-ed-08)

## Last session

- The actual operator egress changed again. The authorized state-only firewall repair restored `.acc3` access; all other rules/authentication were preserved and S4 reconciliation reported no changes.
- The consolidated preview adds Judge and both schedules and updates two NSGs plus App managed diagnostics: 3 additions, 3 updates, zero Terraform destroys. All 33 tracked instances, their IDs, state lineage and serial remain unchanged. Orphan Judge and its OS disk require explicit cleanup approval.
- IMDS provisioning access is restored in configuration; required host and workload metadata denial remains. The approved App-only SMTP NSG and S3 Auth policy are implemented but unapplied. The real preview passes the recovery guard.
- Approved A `55b6170258ce92450d1ee4330bb24145a1382b10` and B `d3bf44ad5143f8486d1b7de460804e521faee3e1`, their verified receipts, shared executor, MinIO archive, private credentials, TLS and fixtures are reused. No release rebuild occurred.
- One private consolidated approval request binds cleanup, the saved preview, a same-scope fresh grant, bootstrap and exact A/B/rollback requests. Both VMs remain deallocated.

## Broken or unverified

- No recovery apply or orphan deletion is authorized yet. The preview has no startup grant. Twelve observed off-hours cannot fit the remaining current-day window; the earliest candidate is 2026-11-30 07:00 UTC, subject to a fresh power/activity audit and consolidated authorization.
- The registered main delivery job cannot execute with both flags disabled. Any S3 operator rehearsal exception needs explicit inclusion in the single approval; native GitHub workflow/Environment acceptance cannot be claimed through that path.
- Actual App preload, protected bootstrap, observed fixture IDs, deployment/rollback, sandbox and shutdown acceptance remain pending.
- The canonical `develop` exchange, budget notification delivery and the S2 App receipt grant remain later-stage work.

## Next action

- Obtain one consolidated authorization, including the delivery-gate decision. At the eligible window, refresh only the bounded startup grant, require identical scope and use the attended guard with independent `.acc1` cleanup. Continue bootstrap and the exact verified releases without minor re-approvals. Stop on changed scope or unresolved mandatory approval. Keep flags disabled, PR #73 draft and S2 untouched.
