# progress.md — azure-walking-skeleton

<!-- Template: docs/process/templates/progress.md. Overwrite this file at the end of every session; keep it under 40 lines. -->

## Verified state

- Branch / worktree — `feature/azure-walking-skeleton`, [PR #73](https://github.com/nvawntien/astracode/pull/73).
- Tasks done — 9/15. Tasks 2.1 and 2.2 are complete. Task 2.3 planning has started.
- Verification — The guarded S3 maintenance apply ended with Azure errors. The recovery plan was prepared from the 27 retained managed instances and passed review of its exact actions. [S3 recovery evidence](../../../docs/evidence/m0-13-phase-a.md#s3-recovery-plan-ed-01-ed-05-ed-08)

## Last session

- The NSG correction keeps platform DNS and App IMDS and explicitly denies Judge IMDS. In the guarded provisioning path, each native schedule now follows its VM and is verified before workload admission or delivery.
- `make test`, strict OpenSpec validation, Terraform schema and graph checks, the retained-disk and mocked replacement scenarios, and 16 guarded-apply regressions passed.
- Saved a compute-disabled S3 maintenance plan from `2a11a4151ee8`. It adds two NSGs and two subnet associations, with zero changes or destroys. Remote state matches the original post-failure snapshot. Both enable flags remain disabled and PR #73 remains draft.

## Broken or unverified

- The schedules, NSGs and both subnet associations are absent. Schedule creation, actual notifications, Azure deallocation and the emergency response during real VM provisioning remain unverified.
- The canonical `develop` exchange remains pending at Task 3.1 before activation.
- Budget notification delivery and the S2 App receipt grant remain later-stage work. S2 has no provisioned resources in this change, and S3 preparation is partial.

## Next action

- Obtain owner approval for the exact four-addition recovery plan. Verify preparation after apply before preparing a separate attended compute plan. [S3 provisioning procedure](../../../infra/azure/README.md#s3-provision-and-deploy)
