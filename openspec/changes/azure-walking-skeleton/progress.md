# progress.md — azure-walking-skeleton

<!-- Template: docs/process/templates/progress.md. Overwrite this file at the end of every session; keep it under 40 lines. -->

## Verified state

- Branch / worktree — `feature/azure-walking-skeleton`, [PR #73](https://github.com/nvawntien/astracode/pull/73).
- Tasks done — 8/15. Task 2.1 is complete. Task 2.2 is in progress.
- Verification — Targeted release policy tests, `actionlint` and strict OpenSpec passed. Azure previously accepted and read back both length-compatible publisher expressions.

## Last session

- S4 scoped grants, state and backup checks are verified. The publisher now has the two reviewed expressions and the reader credential is unchanged. [S4 evidence](../../../docs/evidence/m0-13-phase-a.md#incremental-s4-access-verification-ed-01-ed-03)
- PR #75 merged. The [authorized main probe](https://github.com/nvawntien/astracode/actions/runs/46168415439) reported `startup_failure` with zero jobs. [Draft PR #76](https://github.com/nvawntien/astracode/pull/76) fixes the reusable workflow caller permissions. The review-branch probe compiled and skipped every job as intended. Both enable flags remain disabled.

## Broken or unverified

- Live publisher and reader authentication, the synthetic first-write checks and direct publisher exchange denial await protected registration of the startup fix. The canonical `develop` exchange remains pending at Task 3.1 before activation.
- Budget notification delivery and the S2 App receipt grant remain later-stage work. S2 and S3 were not provisioned.

## Next action

- Register [the startup fix](https://github.com/nvawntien/astracode/pull/76) on protected `main` and dispatch with both flags off. Prepare the S3 plan after Task 2.2 passes.
