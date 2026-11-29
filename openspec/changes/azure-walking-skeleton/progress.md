# progress.md — azure-walking-skeleton

<!-- Template: docs/process/templates/progress.md. Overwrite this file at the end of every session; keep it under 40 lines. -->

## Verified state

- Branch / worktree — `feature/azure-walking-skeleton`, [PR #73](https://github.com/nvawntien/astracode/pull/73).
- Tasks done — 9/15. Tasks 2.1 and 2.2 are complete. Task 2.3 planning has started.
- Verification — The fresh protected `main` probe passed both jobs. It reused the original receipt and confirmed the storage and identity denials. [Hosted evidence](https://github.com/nvawntien/astracode/actions/runs/46216147993)

## Last session

- S4 scoped grants, state and backup checks are verified. The publisher now has the two reviewed expressions and the reader credential is unchanged. [S4 evidence](../../../docs/evidence/m0-13-phase-a.md#incremental-s4-access-verification-ed-01-ed-03)
- [PR #77](https://github.com/nvawntien/astracode/pull/77) merged. The successful fresh dispatch closes Task 2.2 with the first-write evidence from the original run. Both enable flags remain disabled and PR #73 remains draft.
- Staged private S3 preparation inputs and the pinned Terraform provider. The preparation uses Korea Central, the S3 state scope, compute disabled, delivery authorization inactive and a USD 20 budget.

## Broken or unverified

- The saved S3 preparation plan awaits the owner-selected storage prefix, VNet CIDR, UTC window and reference, emergency principal, shutdown recipient, and budget start and recipient.
- The canonical `develop` exchange remains pending at Task 3.1 before activation.
- Budget notification delivery and the S2 App receipt grant remain later-stage work. S2 and S3 were not provisioned.

## Next action

- Review the compute-disabled S3 preparation plan for network, retained App disk, private Key Vault, budget, scoped roles and native shutdown schedules. Compute requires a separate saved plan after both schedules are verified and a fresh startup window is approved. [S3 provisioning procedure](../../../infra/azure/README.md#s3-provision-and-deploy)
