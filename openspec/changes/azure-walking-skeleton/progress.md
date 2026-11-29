# progress.md — azure-walking-skeleton

<!-- Template: docs/process/templates/progress.md. Overwrite this file at the end of every session; keep it under 40 lines. -->

## Verified state

- Branch / worktree — `feature/azure-walking-skeleton`, [PR #73](https://github.com/nvawntien/astracode/pull/73).
- Tasks done — 8/15. Task 2.1 is complete. Task 2.2 is in progress.
- Verification — Eight sanitized GitHub and Azure replays passed locally, including the original 401 and the existing-receipt retry. The 401 replay reproduced the failure against the old classifier. `make test-quick`, `make test`, `actionlint` and strict OpenSpec passed.

## Last session

- S4 scoped grants, state and backup checks are verified. The publisher now has the two reviewed expressions and the reader credential is unchanged. [S4 evidence](../../../docs/evidence/m0-13-phase-a.md#incremental-s4-access-verification-ed-01-ed-03)
- The [protected probe](https://github.com/nvawntien/astracode/actions/runs/46214022370) created one synthetic receipt and verified both identities and the storage denials. Entra denied the direct publisher exchange with HTTP 401 `AADSTS7002131`. [PR #77](https://github.com/nvawntien/astracode/pull/77) recognizes that denial. Both PRs contain the same probe and replay suite, wired into the existing Deployment script checks job. Both enable flags remain disabled.

## Broken or unverified

- Task 2.2 remains open until the protected probe can report the observed denial as a pass. The canonical `develop` exchange remains pending at Task 3.1 before activation.
- Budget notification delivery and the S2 App receipt grant remain later-stage work. S2 and S3 were not provisioned.

## Next action

- Verify the replay step on both PR heads. After [PR #77](https://github.com/nvawntien/astracode/pull/77) merges, dispatch a fresh protected `main` probe against the existing synthetic receipt with both flags off. Prepare the S3 plan after Task 2.2 passes.
