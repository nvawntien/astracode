# progress.md — azure-walking-skeleton

<!-- Template: docs/process/templates/progress.md. Overwrite this file at the end of every session; keep it under 40 lines. -->

## Verified state

- Branch / worktree — `feature/azure-walking-skeleton`, [PR #73](https://github.com/nvawntien/astracode/pull/73).
- Tasks done — 8/15. Task 2.1 is complete. Task 2.2 is in progress.
- Verification — The targeted federation-denial regression and strict OpenSpec passed. Protected run `46214022370` reported failure because its reader job did not recognize the Entra denial code.

## Last session

- S4 scoped grants, state and backup checks are verified. The publisher now has the two reviewed expressions and the reader credential is unchanged. [S4 evidence](../../../docs/evidence/m0-13-phase-a.md#incremental-s4-access-verification-ed-01-ed-03)
- PR #76 merged. The [protected probe](https://github.com/nvawntien/astracode/actions/runs/46214022370) created one synthetic receipt and verified both identities and the storage denials. Entra denied the direct publisher exchange with HTTP 401 `AADSTS7002131`. [Draft PR #77](https://github.com/nvawntien/astracode/pull/77) adds that exact denial code. Both enable flags remain disabled.

## Broken or unverified

- Task 2.2 remains open until the protected probe can report the observed denial as a pass. The canonical `develop` exchange remains pending at Task 3.1 before activation.
- Budget notification delivery and the S2 App receipt grant remain later-stage work. S2 and S3 were not provisioned.

## Next action

- Review [the denial-code fix](https://github.com/nvawntien/astracode/pull/77) for protected `main`. Prepare the S3 plan after Task 2.2 passes.
