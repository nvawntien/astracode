# progress.md — add-quizzes

## Verified state
- Branch/worktree: codex8/quiz-owning-backend, /home/vantien/.cache/astracode-codex8-tmp/worktrees/quiz; owning schema base9eb664ed.
- Selective reuse68612466 imports exact Codex7 Quiz app/contracts/tests source28a6ae9c and exact origin/develop TrackAccess source; Quiz UI is excluded.
- All eight task checkboxes are inherited original app/UI completion records, not evidence that this branch imported UI or activated runtime. No new tasks ticked.
- Explicit parent-authorized owning adapter P2 is the persistence follow-on within existing tasks2.2/2.3; scope is new postgres/quiz_evaluation*.go, candidate/quiz-attempts.sql and adapter-contract.md.
- Go1.25.8 Problem baseline and final go test ./..., go vet ./..., go test -race ./... PASS; logs /tmp/quiz-evaluation-{baseline,unit,vet,race}.log.
- Six focused unit groups PASS: corrupt immutable revision; ignored-error poisoning; confirmed-commit feedback; post-write rollback; global collision/escaped transaction; event privacy/correlation/registry isolation.
- CGO_ENABLED=0 static runner /tmp/quiz-evaluation.test built successfully; local default SQL test skipped without fixture opt-in.
- Parent-reported actual TestQuizEvaluationPostgres ALL9 scenarios PASS in1.07s on disposable PostgreSQL15.6 with official Goose, existing00001/2 + owning candidates00004/5/6/7 + Quiz candidate; cleanup verified.
- SQL scenarios: draft/privacy boundary; concurrent replay/restart; global Quiz/actor collision; retained old revision; exact-binding FKs; hide/current actor rejection; enqueue rollback; post-write/ignored-error rollback; Quiz/anchor lock serialization.
- Independent scoped Codex peer review Archimedes: PASS. This is not a formal ChatGPT exact-commit verdict.
- Strict openspec validate add-quizzes --strict and whitespace checks PASS. Final root make test PASS:627website tests/build,17strict OpenSpec.

## Last session
- Implemented owning Reader/Attempts/AttemptTx with same-primary transaction, global attempt key, canonical typed revision validation, poisoned rollback and original event replay.
- Existing astracode.quiz.answered.v1 uses separate problem-quiz-evaluation-v1 registry/shared outbox; old moderation registry/fingerprint unchanged.
- Candidate quizzes.is_hidden preserves the approved public revision/history; draft NULL remains invisible. No existing pointer guard weakened.
- Updated adapter-contract and this progress with parent-reported actual SQL/review evidence; source and task checkboxes unchanged in this documentation update.

## Broken or unverified
- No active Goose promotion/schema pin, runtime wiring, endpoint/hide API, relay activation, UI import, deployment or production publication authority.
- Current actor rejection tests do not establish live Auth revocation or premium runtime acceptance; DSA containment remains enforced.
- Shared Community artifacts and existing app/domain/TrackAccess/moderation source remain untouched. Parent owns the separate Community artifact conflict.
- Initial npm/webpack EDQUOT failures retained; own worktree/dependency scratch moved home. Accepted Outbox PID-marker timing test failed once; focused race rerun and final unchanged fullroot PASS.

## Next action
- Publish owned adapter increment; require designated exact-head ChatGPT review and green hosted CI; coordinate visibility/schema promotion with Codex7/Codex1 before activation.
