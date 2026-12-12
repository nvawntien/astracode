# Community moderation — Quiz approval persistence

## Verified state
- Task 8.4, Quiz decision slice only. Source 72af5857966826c9f33fee8231c6b5b9fdc3f99b on 40002111.
- PR144 feb766eb retains PR114 9eb664ed. Merge 40002111 preserves PR141 280be319 lookup and tests.
- Integration c00d17d7 uses develop 32db1e88 versions of all six conflicting Community and Quiz documents. Earlier progress and evidence remain in those parents.
- The current moderator must hold the claim on the exact current draft, with an immutable passed quiz-v1 precheck for that revision. The owning transaction checks the canonical Quiz payload, DSA identity, deletion and hide state.
- The decided state precedes the pointer update as required by the anchor trigger. The reservation, draft pointer, approved pointer, decision, command and existing moderation publication commit together. A busy Quiz returns unavailable for same-command retry.
- Coding approval still fails closed pending the actual Judge precheck and dataset cutover.

## Verification
- Integrated Problem go test -race ./..., go vet ./... and strict change validation passed on c00d17d7.
- Baseline make test-quick passed. Go 1.25.8 make test passed on the parent stack with the implementation, 698 website tests, build, Compose and 26 strict OpenSpec items. Final added SQL assertions ran separately with focused race and vet.
- TestQuizApprovalRequiresExactStructuralWitness and TestReviewDecisionRequiresClaimAndAtomicPublication passed, including the coding guard and swallowed failure rollback.
- Disposable PostgreSQL 15.6, non-owner role, Goose 3.30 released 1/2 plus externally applied candidates 4/5/6/7 and quiz-attempts. Initial empty fixture mount corrected before testing. Containers removed.
- TestQuizApprovalPostgres passed 7 scenarios. Foreign claim, busy, hidden, deleted, omitted publication and post-enqueue failure preserved the review. Four concurrent identical requests yielded one new shared publication.
- TestQuizEvaluationPostgres passed 9 scenarios through real approval, including replacement and immutable feedback replay. Admission and precheck setup is synthetic.

## Remaining work
- Keep 8.4 open for actual admission and precheck writers, private authorities and coding approval. Codex7 retains the application and HTTP workflow. Codex1 owns schema promotion, grants and runtime registration.
- Independent PR114/141/144 reviews and integration remain separate. No staging, broker delivery or live learner acceptance claimed.
