# add-quizzes checkpoint

- Separate branch codex8/quiz-practice-recovery starts at PR181 8614e22e.
- Merge71fda29e preserves develop74fc5daa and both Community progress histories.
- Existing accepted Quiz application, registry and publisher retained.
- New NewQuizEvaluationWithRecovery enables original correct DSA capture.
- Capture is the final owning write after callback, before commit, through singleton counter UPDATE and immutable references.
- Reader uses repeatable-read counter/evidence observation, exact event/receipt/publication checks, SHA256 and contiguous bounded pages.
- Legacy NewQuizEvaluation remains compatible. All legacy writers must stop before activation.
- Coverage starts at capture cutover. Pre-cutover history is not claimed.
- Untouched baseline Go1.25.8 make test-quick PASS, quiz-recovery-baseline.log.
- PostgreSQL15.6 TestQuizRecoveryPostgres PASS, original bytes/key/digest, replay, incorrect answer, visibility changes, missing tail, corrupt digest, rollback, final capture failure and late commit overlap (final run 0.62s).
- Task7.2 remains open for actual native adoption and Quiz-to-Learning runtime overlap.
- Candidate schema requires Codex1 official version/grants and shared evidence retention.
- Native authenticated Learning transport belongs to Codex1. No public route or activation.
- No staging or product demo acceptance claimed.
- Focused final PostgreSQL adapter race/vet PASS. Reader also validates tail when cursor equals counter.
- Full make test PASS: Go/race/vet, website915 tests/48 files/build, Compose and39 strict OpenSpec items.
- Final tail-only source delta separately passed adapter race/vet and actual PostgreSQL0.62s.
- Evidence logs: quiz-recovery-full.log and quiz-recovery-sql/tests.log under home task cache.
