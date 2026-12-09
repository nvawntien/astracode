# add-contests progress

## Verified state

- Branch `feature/add-contests` in the dedicated Codex5 worktree, from `93dd209ebc9eef85680711887c3d43d8b678e8b8`.
- Independent Gate 1 PASS for `0395dfe1d8c040129695fa20069cc61a0aa3ebb1` and bounded Apply for tasks 1.1–1.5 are [recorded on PR116](https://github.com/nvawntien/astracode/pull/116#issuecomment-7548446246).
- Strict local OpenSpec 16 passed, zero failed. Go formatting inspection, candidate fixture `bash -n` and diff whitespace checks passed.
- Hosted [OpenSpec](https://github.com/nvawntien/astracode/actions/runs/48284978970) and [existing CI](https://github.com/nvawntien/astracode/actions/runs/48284979017) passed at `5ae590d273ac492ad0f75f825b38677d29432378`. Existing hosted Go/SQL jobs do not include Contest.
- No implementation task ticked. Go and SQL test sources are present and await applicable verification.

## Last session

- Contest Core implemented complete matching reservation evidence, recoverable intent, immutable revisions and atomic registration through a required publication port (`d6d99dae`).
- Reminder Authority implemented Authorize, Resolve and RecordOutcome over the owning transaction (`107c021d)). Deterministic tests include both race orders, ExactExclusiveGrantDeadline, DelayedCommitPreservesExpiredGrantEvidence, same-attempt deferral and LostOutcomeAndSamePredecessorReevaluation.
- PostgreSQL adapter, candidate DDL and fixture enforce serialized authority with post-lock time and immutable evidence (`cf0178a7`, `69cf8249`). Cross-review corrected signed-int64 writes, canonical binding evidence, predecessor recovery through seals and candidate terminal outcome constraints.
- Added opt-in `TestAuthorityPostgreSQLRecoversGrantOutcomeAndSeal` plus raw SQL storage and lock-wait fixtures. The composed fixture covers primary recovery after lost commit responses and terminal seal recovery. Both race orders are covered by deterministic application tests.

## Broken or unverified

- Pending approved Contest module and hosted test/race/vet enrollment. Opt-in source uses the repo's pgx v5 driver and needs its module dependency, disposable SQL authority and fixture execution. Composed SQL race coverage for both Authorize/reschedule and Authorize/seal orders remains open.
- Post-lock observations and commit recovery do not establish physical commit cutoff, clock skew, workload identity or managed readiness.
- PR110 native mapping and owner acceptance, Codex2 exact relay pin, follow-on scheduler/producer and all activation remain separately gated.

## Next action

- Obtain focused independent source review and actual Contest-hosted verification before task accounting and accepted handoff. Keep M1-03 and M1-10 as full M2-01 prerequisites.
