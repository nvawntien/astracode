# progress.md — add-quizzes

## Verified state
- Branch/worktree: codex7/quiz-access-evaluation, /tmp/codex7-quiz-20261211; base 9b3c1f7c.
- Go toolchain: GOTOOLCHAIN=go1.25.8 for every recorded final check.
- Untouched baseline make test-quick PASS; /tmp/codex7-quiz-baseline.log. Initial empty scaffold validation failed, scaffold removed and baseline rerun successfully before implementation.
- Final make test PASS (exit 0); /tmp/codex7-quiz-full-final.log: Go modules tests/vet/race, website typecheck, 632 tests/26 files, production build, Compose and strict OpenSpec (16 passed).
- Earlier full run interrupted (exit 143) for parent-requested cancellation/identity fixes; /tmp/codex7-quiz-full.log; superseded by final PASS.
- Problem module go test ./..., go test -race ./..., go vet ./... PASS after cancellation/identity fixes.
- Shared contenttrack tests/race/vet PASS; reused lifecycle package tests PASS; all 12 reuse blobs match source SHAs exactly.
- Tasks 1.1–1.2: strict OpenSpec validation, reuse manifest/blob checks and separate reuse commit 5c42cd3c.
- Tasks 2.1–2.3/3.1: TestPublishedReadProjectionAndSecrecy, TestAccessExpiryUsesCurrentClockAndPreservesDSAContainment, malformed-ID/option tests, authoritative evaluation/event secrecy, original-feedback replay/replacement/conflict, sanitized rollback/ambiguous commit and ignoring-cancel tests PASS.
- Public/internal association: TestPublicQuizAndInternalContentIdentityAreDistinct PASS; QuizID and ContentID fixtures are distinct; historical anchor mismatch fails closed.
- Task 3.0: parent commit efa59529; parent-reported five focused Vitest tests/typecheck/eslint PASS; combined full check includes parent UI.
- Task 3.2: final full check + strict validation + diff check PASS; commit scopes checked and all authored work committed.

## Last session
- Implemented dormant safe published read, authenticated exact-revision evaluation and atomic attempt/result + existing event intent port.
- Post-answer feedback comes only from exact graded immutable revision after confirmed commit/replay; no pre-answer or failure feedback.
- Corrected inconsistent POST example in successor history; published contract e9c75187 preserved.
- No routers/gateway/proto/events/migrations/CI/deployment or other-owner source changed by backend agent.

## Broken or unverified
- No owning Quiz persistence adapter, durable database/outbox acceptance, runtime wiring or activated endpoint. Protocol doubles prove application behavior only.
- Publication mapping/policy, immutable storage/retention, primary-backed atomic attempt/event persistence and recovery require owning implementation/review; exact prerequisites in design.md.
- ChatGPT REQUEST_CHANGES at6778e4b4: formatter + account-scope finding. Pinned formatting corrected ined54d3ca; QuizPractice now uses existing AuthProvider identity/loading, per-account key and layout cleanup to abort stale reads/submits and clear old attempt/results before paint.
- Six focused UI tests, typecheck, pinned tooling format and ESLint PASS. After current Foundation95/e0cca3ab synchronization in0e412f67, exact integrated Go1.25.8 make test PASS:704frontend tests/29files/build, Go/vet/race, Compose, strict26/26; /home/vantien/.cache/astracode-codex7/quiz-auth-integrated-full.log. Quiz correction/evaluator blobs unchanged from04a1f9be.
- Premium runtime remains denied under DSA-only containment, including staff. Build emits existing unrelated lint warnings.

## Next action
- PR133 source backend28a6ae9c/UIefa59529/reuse5c42cd3c. Owner permits develop approval bypass only after explicit exact-head ChatGPT PASS and green required CI/no conflicts. Prior helper reviews are not ChatGPT PASS; no merge performed. Hosted CI/review are recorded in PR133.
- Codex8 supplies owning Reader/Attempts/Outbox adapters; Codex1 coordinates registration/migrations. Issues128/124 carry stable public contract and source handoff. Do not activate or relax containment before actual acceptance.

## Notes for the reviewer
- api-contract.md is the early client handoff; reuse.md records exact provenance; all eight bounded tasks complete, runtime work explicitly excluded.
