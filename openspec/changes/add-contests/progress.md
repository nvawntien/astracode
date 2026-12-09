# add-contests progress

## Verified state

- Contest Core and CONTEST-R01 independently accepted at `a474532d2cd888725319d4119f692ae74157caf0`, tested merge `f42d0a2bb0361db80215bbf00378804b17ed6dd4`. Hosted unit/race/vet and tagged enumeration passed, strict OpenSpec 16/16, and overall checks 20 successes and 3 intentional skips. [Acceptance](https://github.com/nvawntien/astracode/pull/116#issuecomment-7550713131)
- The one approved PostgreSQL invocation on the same immutable source passed. All four input hashes matched. The three composed test suites and 12 subtests passed without skips. Elapsed 31 seconds, exit 0. The pinned PostgreSQL 15.6 digest matched on the networkless runner container with TCP disabled. Independent postflight found zero processes, containers and scratch paths. The recipe confirmed socket cleanup. [Run attempt 1](https://github.com/nvawntien/astracode/actions/runs/48301057515/job/148293150881)
- Task 1.5 completed with the exact source review, hosted verification and immutable handoffs to [PR110](https://github.com/nvawntien/astracode/pull/110#issuecomment-7550903846) and [Issue94](https://github.com/nvawntien/astracode/issues/94#issuecomment-7550904328). Tasks 1.1–1.3 remain checked.

## Remaining evidence and dependencies

- Task 1.4 remains unchecked. Composed lock-wait crossing start and repeated grant/outcome rollback and recovery test source exists on separate commit `a6f7bc36bfc265e570c65ac8f8d69c9eabd772f8`. It was excluded from the approved campaign and has no execution evidence. Its run requires separate exact-source authority. Physical cutoff, production DB role safeguards and managed readiness remain separate.
- Task 2.1 requires Codex2's explicit reviewed outbox package adoption pin and Contest registration/starting-soon stream, subject and partition mapping, then bounded Apply. The requested slice is the owning scheduler, logical reminder deduplication and registration/reminder publications on the same business transaction. No additional relay. [Coordination](https://github.com/nvawntien/astracode/issues/94#issuecomment-7550854814)
- Native exact-artifact concurrence awaits Codex4's single revision and SHA256. Contest acknowledged the strictly exclusive retry hint and omission at or after start. Joint owner/security acceptance and generation remain pending. [Native decision](https://github.com/nvawntien/astracode/pull/110#issuecomment-7550901422)
- M1-03 and M1-10 remain full M2-01 prerequisites. The accepted Core/Authority and frozen campaign inputs were preserved.
