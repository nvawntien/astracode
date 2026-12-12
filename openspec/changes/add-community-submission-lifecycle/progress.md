# Community moderation — successful Quiz precheck

## Verified state
- Task 8.4, admitted Quiz precheck only. Implementation 9727d587ee271c49b3f1583e54a6105b202bca5e against 84f72ad2.
- Separate worktree from #181 8614e22e. Normal merges c5dc5827 and 84f72ad2 retain #170 2f37b1ef and develop 74fc5daa including #178 and #191. Prior evidence remains in those parents.
- ReviewUnitOfWork.CompleteQuizPrecheck takes the same-primary publication writer and QuizPrecheckInput. Retry identical trusted author, actor, frozen binding, command, attempt and precheck IDs. Success returns the precheck ID.
- The transaction locks the admitted current draft, uses Codex7 QuizStructuralPrecheck on canonical immutable data, saves only its binding evidence, and writes the pass/Pending pair with original submitted origin and database timestamps. The reservation remains held.
- Existing moderation approval and Quiz evaluation PostgreSQL fixtures now exercise the actual precheck. No new migration, route, registration, event or feature flag.

## Checks
- Go 1.25.8 baseline make test-quick passed 32 strict items before develop synchronization. Integrated Problem tests, vet and race passed.
- Non-owner PostgreSQL 15.6 fixture with Goose 3.30 released 1/2 and external lifecycle 4–7 plus quiz-attempts. TestQuizPrecheckPostgres (4), TestQuizApprovalPostgres (7) and TestQuizEvaluationPostgres (9) passed together. Fixture removed.
- The first combined run correctly rejected an inconsistent live/deleted review left by a negative approval case. The fixture now supersedes that review after verifying denial. Production digest unchanged.
- Unadmitted, hidden and foreign bindings denied. Concurrent retries produced one evidence record and one ordered pair. A second-write failure retained the original bytes, state and audited counts. Pending increased only the Quiz count by one. Restart replay and cross-review attempt fencing passed.

## Remaining work
- Task 8.4 stays open. Admission setup was synthetic. Draft/admission writers and authenticated application invocation remain separate. No coding approval, live deployment or Learning recovery claim.
- Issue #127 comment 7650198364 supplies the exact integration call. Codex7 retains the application workflow. Preserve the independently reviewed parent boundaries.
