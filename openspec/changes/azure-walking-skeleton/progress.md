# progress.md — azure-walking-skeleton

<!-- Template: docs/process/templates/progress.md. Overwrite this file at the end of every session; keep it under 40 lines. -->

## Verified state

- Branch / worktree — `feature/azure-walking-skeleton`, [PR #73](https://github.com/nvawntien/astracode/pull/73).
- Tasks done — 7/15, Phase A. Task 2.1 is in progress.
- Local verification — `make test-quick`, `make test`, strict OpenSpec (11), Terraform validate, release policy/delivery tests (11), and `actionlint` passed. Prior Terraform mocked tests passed (6 S4, 10 environment).

## Last session

- The private initial S4 plan proposed 18 creates. The saved plan confirms receipt-only Internet reachability, locked retention, three state operator grants and the USD 10 budget. S4 apply remains unauthorized. [Preflight evidence](../../../docs/evidence/m0-13-phase-a.md#simplified-architecture-preflight)
- [Draft PR #74](https://github.com/nvawntien/astracode/pull/74) binds both publisher credentials to the reusable workflow and gives direct reconciliation a reader identity. S2/S3 still use their direct delivery subjects. Both enable flags were unset.

## Broken or unverified

- Task 2.1 still needs the protected GitHub transition, approval/federation readiness and exact S4 plan review. Live publisher exchange and direct-job denial still need verification against the Azure preview API. The proposed acc5 backup grant awaits explicit approval.
- Live S4 storage and receipt checks belong to 2.2. Actual S3 schedule creation, VM Run Command, isolation, recovery and deallocation belong to 2.3–2.4.

## Next action

- Review the [maintenance draft](https://github.com/nvawntien/astracode/pull/74) and the [initial S4 saved plan](../../../infra/azure/README.md#task-22-first-time-s4-bootstrap). Apply only after separate authorization.
