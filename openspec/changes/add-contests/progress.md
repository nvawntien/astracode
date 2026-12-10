# add-contests progress

## Verified state

- Branch: `codex5/contest-persistence-followon`; source `a6f7bc36bfc265e570c65ac8f8d69c9eabd772f8`. Accepted PR116 accounting was narrowly adopted from `fce236d58410331e8bb950add1aa9fac1f44b7b8` with recorded cherry-pick provenance; no accepted source was changed.
- Contest Core and CONTEST-R01 independent PASS remains at `a474532d2cd888725319d4119f692ae74157caf0`, tested merge `f42d0a2bb0361db80215bbf00378804b17ed6dd4`. Hosted unit/race/vet, tagged enumeration, strict OpenSpec 16/16 and 20 successful checks/3 intentional skips remain valid for that source. [Acceptance](https://github.com/nvawntien/astracode/pull/116#issuecomment-7550713131)
- The single approved PostgreSQL invocation at a474532d passed all three composed suites/12 subtests with no skips, four matching input hashes and verified process/container/scratch/socket cleanup. Its one-shot execution authority is consumed. [Run48301057515 attempt1](https://github.com/nvawntien/astracode/actions/runs/48301057515/job/148293150881)
- Tasks1.1–1.3 remain checked. Task1.5's accepted-source review and immutable [PR110](https://github.com/nvawntien/astracode/pull/110#issuecomment-7550903846)/[Issue94](https://github.com/nvawntien/astracode/issues/94#issuecomment-7550904328) handoffs remain complete; no follow-on review or SQL PASS is inferred.
- This session: strict `openspec validate add-contests --strict`, `bash -n services/contest/candidate/verify.sh` and `git diff --check` PASS. Frozen four campaign hashes match a474532d; added cutoff test SHA256 is `dbbe43a871e321ac9a9424113e7337c6d5105fc333857f7969f3f893e8a34e79`. No local Go build or resource execution.

## Last session

- Fetched refs and verified clean follow-on worktree. Read current PR116/Issue94 decisions and preserved accepted source/accounting. Hosted Contest checks at fce236d5 are green ([48301459967](https://github.com/nvawntien/astracode/actions/runs/48301459967)); they do not contain or compile the new cutoff test.
- Submitted the concrete five-input exact-source follow-on review/SQL execution request in [PR116](https://github.com/nvawntien/astracode/pull/116#issuecomment-7592052068). Requested the reviewed outbox pin, transaction contract/prerequisites and concrete mapping directly from Codex8 through existing [Issue94](https://github.com/nvawntien/astracode/issues/94#issuecomment-7592053508) coordination.

## Broken or unverified

- Task1.4 remains unchecked. `TestAuthorityPostgreSQLLockWaitCrossingStart` and `TestAuthorityPostgreSQLRepeatedRollbackAndRecovery` at a6f7bc36 require focused independent test-source review, hosted compile/checks, and separate exact-source fixture authorization before execution. No second SQL invocation is authorized.
- Task2.1 requires Codex8's reviewed outbox adoption pin and exact contest-lifecycle mapping plus bounded Apply; no scheduler/producer implementation is authorized by the source-preparation grant. The required registration publication seam remains.
- PR110 native exact-artifact concurrence and joint owner/security/generation are separately coordinated by the Codex5 lead; this persistence work does not decide them. Physical cutoff, production DB-role safeguards, managed readiness and full M2-01 M1-03/M1-10 prerequisites remain open.

## Next action

- Obtain the exact PR116 execution/review decision and source-check enrollment; execute only its authorized immutable source. Consume the reviewed Codex8 handoff only after reading the latest discussion.
- Do not modify accepted authority/campaign inputs, active schema, shared registries or canonical specs; no runtime, protected merge, staging, archive, deployment or activation.
