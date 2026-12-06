# progress.md — fix-outbox-relay-delivery

## Verified state
- Branch/worktree: feature/fix-outbox-relay-delivery; astracode-m1-13; PR #89 remains draft.
- Reviewed baseline db21357; authorized isolated tasks 1.1–1.4 and revised findings I01–I04 only.
- Baseline/final pkg Go 1.25.8 unit/race/vet PASS; strict OpenSpec PASS.
- Tasks complete: 1.1 baseline/dependencies, 1.2 isolated scheduler/values/lifecycle, 1.4 synthetic publication/replay.
- Race result: 53 top-level PASS (25 outbox); eleven PostgreSQL SKIP; zero failures.
- Latest evidence: review-continuation.md; prior bounded-apply-evidence.md is historical.

## Last session
- Separate documentation PR #91 at f8b024469529f781e6d0eabe2672791c37a239ee; revised workload remains unmerged.
- I01: independent bounded workers, immediate eligible backlog progress; idle/error polling only.
- I02: current unresolved dispatch + valid ACK required; no reserved release/defer/fabricated pre-send outcome.
- I03: atomic takeover uncertainty once per unresolved dispatched generation; undispatched/failure states distinct.
- I04: sole numeric group signal before sole Wait; repeated cleanup cannot signal recycled identity.
- M0-14 pinned 0a3ca4429c68e9a7ca66409125f09b90502879e2; protected runtime seams unchanged.

## Broken or unverified
- User holds PostgreSQL execution pending exclusive M0-14 timing coordination; no fixture/resource started.
- Task 1.3 implemented but eleven DB tests unexecuted; stays unchecked. Total remains 3/13.
- I02/I03 SQL behavior, healthy Kafka throughput, helper connection cost/container PID 1/resource limits unverified.
- Candidate sender retained; simpler persistent supervised alternative documented for review, not implemented.
- Initial scheduler regression returned worked=false and failed; corrected; final unit/race PASS.
- No production service/migration/manifest/judge/event/accepted ADR/main-spec/product NFR edits in PR #89.

## Next action
- Independent review; resume DB execution only after explicit timing coordination within the authorized budget.
- Tasks 2.1–3.3 remain blocked on reviewed M0-14 integration and separate apply authorization.
- Do not touch member worktrees/native/shared resources, schemas, deployment or Azure.

## Notes for the reviewer
- New workload assumptions are sensitivity input from unmerged PR #91, not accepted requirements.
- Existing evidence remains valid for its original scope; no throughput/Contest NFR acceptance claimed.
- Normal CI is separate from opted-out shared-store evidence; exact SHA/check results recorded in PR/final.
- No Gate 2, bypass, merge, archive or deployment authorized.
