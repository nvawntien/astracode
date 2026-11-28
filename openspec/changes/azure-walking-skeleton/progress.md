# progress.md — azure-walking-skeleton

<!-- Template: docs/process/templates/progress.md. Overwrite this file at the end of every session; keep it under 40 lines. -->

## Verified state

- Branch / worktree — `feature/azure-walking-skeleton`, [PR #73](https://github.com/nvawntien/astracode/pull/73).
- Tasks done — 8/15. Task 2.1 is complete. Task 2.2 is in progress.
- Verification — `make test-quick`, `make test` and strict OpenSpec passed. The incremental Terraform apply added three grants, preserved the remote state and all existing managed resource IDs, and a follow-up plan reported no changes.

## Last session

- Created the two S4 receipt identities, applied the three scoped grants, and verified acc5 can list only the backup container among the tested S4 containers. The reader credential read back exactly as reviewed. [S4 evidence](../../../docs/evidence/m0-13-phase-a.md#incremental-s4-access-verification-ed-01-ed-03)
- The publication and delivery flags remain disabled. PR #73 remains draft.

## Broken or unverified

- Azure rejected both reviewed publisher expressions because their subject comparands exceed 128 characters. The publisher has no federated credential. The existing workflows skip both receipt logins while publication is off. Authenticated receipt authorization and immutable first-write evidence remain pending.
- Budget notification delivery and the S2 App receipt grant remain later-stage work. S2 and S3 were not provisioned.

## Next action

- Review publisher expressions that fit the Azure limit and preserve the exact repository, caller, branch, environment and reusable workflow trust. Review a probe in the existing protected caller and reusable workflow that exercises receipt access with publication off. Prepare the S3 plan after Task 2.2 passes.
