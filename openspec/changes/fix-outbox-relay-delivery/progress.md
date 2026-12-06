# progress.md — fix-outbox-relay-delivery

## Verified state
- Branch/worktree: feature/fix-outbox-relay-delivery; astracode-m1-13; PR #89 remains draft.
- Gate 1 approved at 3df0fbf4fc809284aaa8418d450339b0fce67c05; bounded apply only 1.1–1.4.
- Baseline pkg Go 1.25.8 test/vet PASS; current pkg unit/race/vet PASS; strict OpenSpec PASS.
- Tasks done: 1.1 toolchain/Git/overlap; 1.2 shared values/claims/supervised lifecycle unit/race; 1.4 synthetic recovery/replay/durable consumer.
- Current evidence: bounded-apply-evidence.md, including exact commands, counts, limitations and budgets.

## Last session
- Goal: implement isolated shared work and stop at the bounded checkpoint.
- Changed: pkg/outbox only plus this change's task/progress/verification/integration records and checker.
- M0-14 head 8af49e2406530d5522af4c500427d20924126884 inspected through committed Git objects.
- Existing protected runtime seams unchanged since 491862d; 10 direct future overlaps + 15 protected dependencies remain.

## Broken or unverified
- Task 1.3 store/fixture/test code implemented, NOT complete: all nine PostgreSQL tests SKIP without resource authorization.
- Healthy Kafka startup/connection cost, production helper packaging, container PID 1 reaping and resource limits unverified.
- Cleanup-timeout failure uses synthetic unhealthy-state tests; uninterruptible kernel cleanup not induced.
- One initial errors.Join equality assertion failed; corrected to errors.Is; final tests PASS.
- M0-14 integration and M1-06 real mapping/schema review remain pending; shared manifests/member files unchanged.
- No database/broker/container started, native fixture, benchmark, Azure, cutover or deployment run.

## Next action
- Independent bounded-checkpoint review; seek separate disposable-fixture budget before executing 1.3 evidence.
- Tasks 2.1–3.3 blocked on reviewed M0-14 integration and further apply authorization.
- Do not touch: member branches/worktrees, production migration/wiring, judge contracts, accepted ADRs, main specs or delivery plan.

## Notes for the reviewer
- Synthetic filesystem consumer proves the test protocol, not production consumer/database or Kafka acceptance.
- Local Linux non-root supervised tests pass; candidate production architecture remains unproven pending isolated resources.
- Existing OpenSpec config rule-shape warnings were handled manually; shared config untouched.
- No Gate 2, admin bypass, merge, archive or deployment authorized. Exact checkpoint SHA/CI recorded in PR and final response.
