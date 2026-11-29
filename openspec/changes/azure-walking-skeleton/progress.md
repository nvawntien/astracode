# progress.md — azure-walking-skeleton

<!-- Template: docs/process/templates/progress.md. Overwrite this file at the end of every session; keep it under 40 lines. -->

## Verified state

- Branch / worktree — `feature/azure-walking-skeleton`, [PR #73](https://github.com/nvawntien/astracode/pull/73).
- Tasks done — 9/15. Tasks 2.1 and 2.2 are complete. Task 2.3 planning has started.
- Verification — The guarded S3 maintenance apply ended with Azure errors. Remote state and live inventory confirm the partial outcome. [S3 apply evidence](../../../docs/evidence/m0-13-phase-a.md#s3-preparation-apply-ed-01-ed-05-ed-08)

## Last session

- S4 scoped grants, state and backup checks are verified. The publisher now has the two reviewed expressions and the reader credential is unchanged. [S4 evidence](../../../docs/evidence/m0-13-phase-a.md#incremental-s4-access-verification-ed-01-ed-03)
- [PR #77](https://github.com/nvawntien/astracode/pull/77) merged. The successful fresh dispatch closes Task 2.2 with the first-write evidence from the original run. Both enable flags remain disabled and PR #73 remains draft.
- Applied the approved S3 maintenance plan once through `reviewed-apply.py`. Remote state contains 27 of 33 planned instances and zero unplanned instances. Azure confirmed zero VMs, the scoped emergency grant, the staged delivery identity and the USD 20 budget. Delivery has zero Azure role assignments.

## Broken or unverified

- Azure returned HTTP 400 `ComputeVmNotFound` for both native schedules and HTTP 400 `SecurityRuleInvalidAccessType` for both NSGs. The schedules, NSGs and both subnet associations are absent.
- The canonical `develop` exchange remains pending at Task 3.1 before activation.
- Budget notification delivery and the S2 App receipt grant remain later-stage work. S2 has no provisioned resources in this change, and S3 preparation is partial.

## Next action

- Review the Azure errors and retained S3 state before any recovery work. The follow-up and compute plans remain pending. [S3 provisioning procedure](../../../infra/azure/README.md#s3-provision-and-deploy)
