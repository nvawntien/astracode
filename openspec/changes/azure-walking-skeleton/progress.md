# progress.md — azure-walking-skeleton

<!-- Template: docs/process/templates/progress.md. Overwrite this file at the end of every session; keep it under 40 lines. -->

## Verified state

- Branch / worktree — `feature/azure-walking-skeleton`, [PR #73](https://github.com/nvawntien/astracode/pull/73).
- Tasks done — 8/15. Task 2.1 is complete. Task 2.2 is in progress.
- Verification — `make test-quick`, `make test` and strict OpenSpec (11) passed. Terraform applied the reviewed S4 plan and a normally locked follow-up plan found no changes.

## Last session

- [PR #74](https://github.com/nvawntien/astracode/pull/74) merged to `main`. Verified workflow registration, protected Environments, repository OIDC template, disabled legacy workflows and both enable flags off. PR #73 remains draft. [Preflight evidence](../../../docs/evidence/m0-13-phase-a.md#simplified-architecture-preflight)
- Applied the approved plan in S4 and migrated state to `astras4state/s4-tfstate`. Verified state locking, three positive state access checks, six cross-slot denials, 35-day locked receipt retention, anonymous receipt denial and the USD 10 budget configuration. [S4 evidence](../../../docs/evidence/m0-13-phase-a.md#s4-bootstrap-verification-ed-01-ed-03-ed-10)

## Broken or unverified

- Task 2.2 still needs separately authorized backup and receipt identity stages and their live access and immutable first-write checks. The proposed acc5 backup grant awaits explicit approval.
- Budget notification delivery, live token exchanges and actual S3 schedule creation, VM Run Command, isolation, recovery and deallocation remain pending. S2 and S3 were not provisioned.

## Next action

- Review the next [S4 identity and access stage](../../../infra/azure/README.md#task-22-first-time-s4-bootstrap). S3 provisioning requires separate authorization.
