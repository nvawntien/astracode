# progress.md — azure-walking-skeleton

<!-- Template: docs/process/templates/progress.md. Overwrite this file at the end of every session; keep it under 40 lines. -->

## Verified state

- Branch / worktree — `feature/azure-walking-skeleton`, [PR #73](https://github.com/nvawntien/astracode/pull/73).
- Tasks done — 9/15. Tasks 2.1 and 2.2 are complete. Task 2.3 preparation is verified.
- Verification — The exact guarded S3 recovery apply made four additions. A follow-up preparation plan reported no changes. [S3 recovery evidence](../../../docs/evidence/m0-13-phase-a.md#s3-recovery-plan-ed-01-ed-05-ed-08)

## Last session

- Azure matched all 20 reviewed NSG rules and both subnet associations. Remote state has 31 managed instances with all 27 original IDs preserved. There are zero VMs, schedules or delivery grants.
- Independent review and hosted checks passed at `8bed924`. Both pipeline enable flags are off and PR #73 remains draft. Local `make test-quick` and the guard passed.
- The independent `.acc1` emergency principal and workload-scoped grant are verified. Select the S3 subscription for that profile in the attended compute session.
- The protected compute preview from `8bed924` contains two VMs, two dependent schedules, the retained App disk attachment and one Terraform admission update. The 31-instance state matches its post-apply snapshot.

## Broken or unverified

- Schedule creation, actual notifications, Azure deallocation and the emergency response during real VM provisioning remain unverified.
- The canonical `develop` exchange remains pending at Task 3.1 before activation.
- Budget notification delivery and the S2 App receipt grant remain later-stage work.

## Next action

- Save a fresh compute plan after 07:00 UTC and bind it to a short exact-pair startup grant. Use an expiry no later than 17:40 UTC to leave time for emergency reconciliation plus 30 minutes before native shutdown at 18:30 UTC. Obtain approval of the fresh digest and use an attended terminal with the separate emergency profile. [S3 provisioning procedure](../../../infra/azure/README.md#s3-provision-and-deploy)
