# progress.md — add-quizzes

## Verified state
- Branch/worktree: codex7/quiz-http-integration, durable quiz-http worktree; normal develop integration preserves reviewed01457ee79aaaf734a7a938a5050a5601f6c9182b HTTP source.
- Source commit: aee4dd1b88b58b068fe238e20bfc6be87ce51727; only new HTTP handler/tests.
- Baseline: inherited exact 04a1f9be recorded full PASS, /tmp/codex7-quiz-account-full.log (explicitly authorized alternative). Fresh make test-quick passed Go then failed TS5033 writing generated tsconfig.tsbuildinfo; /tmp/codex7-quiz-http-baseline.log. Immediate npm run typecheck retry PASS; no tracked repair.
- All Go verification used GOTOOLCHAIN=go1.25.8.
- Task 4.1: TestVerifiedClaimsAndGuestProjection, TestAuthenticationBeforeParsingAndSpoofing, TestStrictAnswerBodyBeforeApplication, TestAnswerSizeBoundaryAndIntegerRange PASS.
- Task 4.2: TestSanitizedErrorMappingAndNoFeedback, TestCanceledResultsNeverDiscloseFeedback, TestRealServiceActorBindingAndContainment PASS.
- Focused: go test, go test -race, go vet ./internal/adapter/inbound/http/handler/quiz ./internal/application/usecase/quiz from services/problem all exit 0.
- Initial full make test PASS (663frontend tests/strict18). Integrated current develope0cca3ab in9795bcab without conflicts; final Go1.25.8 make test PASS:704frontend tests/29files/build, Go/vet/race, Compose, strict26/26; /tmp/codex7-quiz-http-integrated-full.log. Quiz frontend/evaluator blobs equal corrected13304a1f9be.
- Final documentation strict validation and git diff --check PASS; tasks 4.1–4.2 fulfilled. Earlier tasks 1–3 evidence retained in inherited 04a1f9be progress/history.

- PR133 reviewed9ef69eae correction is MERGED as e5b29b21; normal merge preserves its formatter/account-session source unchanged. Current integration regression/CI follows.

## Last session
- Added unregistered Gin Detail/Answer methods wrapping exact application Read/Evaluate interface; no second grader.
- Actor only from pkg/auth.GetClaims; guest reads, authenticated answers before parsing; zero premium expiry.
- Strict three-field token parser, canonical nonzero UUIDs, integer options 1–4, 1024-byte body cap (NON-BREAKING design clarification).
- Existing envelope/codes and fixed safe messages; no raw error logging; no-store on every handler path; cancellation suppresses success/feedback.
- HTTP tests include real application replay/binding and containment using protocol doubles only.

## Broken or unverified
- No live routes, composition, owning Quiz SQL acceptance/durable Outbox evidence or deployment. Existing activation blockers in design.md still apply.
- Premium remains denied including staff; shared Claims lacks expiry. Future verified entitlement propagation coordinated with Codex4, not inferred from headers.
- Full build emits existing unrelated lint warnings. Initial baseline generated-file write failure did not recur in full verification.

## Next action
- Publish a source handoff stacked after PR133; keep new handler source independently reviewable. Codex8 owns Reader/Attempts storage, Codex1 integration and Codex2 gateway/deployment; registration remains disabled.
- Do not touch application, frontend, shared auth, routers, container, gateway, proto, migrations, CI/platform or production.

## Notes for the reviewer
- api-contract.md unchanged and authoritative. Separate source commit is independently reviewable; design/tasks/progress describe only this dormant increment.
