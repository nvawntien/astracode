# progress.md — add-quizzes

## Verified state
- Branch/worktree: codex7/quiz-runtime-integration, /home/vantien/.cache/astracode-codex7/worktrees/quiz-runtime.
- Base: current develop a7a3aecb; normal merge76bd3236 preserves HTTP14301457ee7 and Quiz1339ef69eae/provenance without conflicts. No owning144 source imported.
- Baseline GOTOOLCHAIN=go1.25.8 make test-quick PASS; durable runtime-baseline.log in /home/vantien/.cache/astracode-codex7.
- Final GOTOOLCHAIN=go1.25.8 make test PASS (exit0): all Go module tests/vet/race,757 frontend tests/35files, production build with /quizzes/[id], Compose, strict OpenSpec30/30. Durable quiz-page-full.log in the same cache directory.
- Focused npm test -- tests/quiz-page.test.ts tests/quiz-practice.test.ts PASS9; typecheck, format:check:tooling, scoped ESLint PASS.
- Focused Problem handler/evaluator go test -race and go vet PASS; strict add-quizzes validation/diff check PASS.
- Task5.1: page tests use real shared API client/explicit fetch fixtures for safe detail→revision-bound answer→committed feedback, Guest disabled answer/sign-in return, unavailable API with no fabricated content.
- Task5.2: TestVerifiedClaimsAndGuestProjection covers typed PremiumUntil propagation on GET/POST with spoofed header; TestRealServiceActorBindingAndContainment still denies premium tracks for entitled users/admins.
- Prior tasks1–4/source/reviews remain preserved. Exact app/API/account-switch test bytes match143; only page/sign-in link/verified claims source changes in this increment.

## Last session
- Recovered clean work and published sources after /tmp worktree cleanup; durable home worktree replaces expired /tmp paths.
- Added AppShell Quiz page and existing /login?next= flow. Used now-available verified Claims.PremiumUntil; no raw-header authority or containment relaxation.
- Focused Codex peer delta review: no findings; this is not designated ChatGPT acceptance or formal GitHub approval.
- Requested actual ChatGPT re-review of1339ef69eae in PR comment7643899246; its22SUCCESS/3conditionalSKIPPED readback does not supersede REQUEST_CHANGES at6778e4b4.

## Broken or unverified
- No live Quiz API registration, runtime composition, gateway mapping or production SQL/publication acceptance is established by the page or fetch fixtures.
- Owning adapter144feb766eb now normally integrated unchanged: Codex8 actual PG15.6 TestQuizEvaluationPostgres9scenarios PASS (1.07s), 12-concurrent replay/restart, retained feedback, hidden/deleted denial, global collision, exact FK and atomic Outbox rollback; original adapter-contract.md retained. Schema promotion/approval remain Codex1/Codex8 prerequisites.
- Community D01 account authority/private freshness/D06 precheck requested in127comment7643969227. No fabricated eligibility/precheck/publication; accepted131 implementation remains merged.
- Premium runtime remains denied under DSA containment, including staff. Full build has pre-existing unrelated lint warnings.
- PR155 sourceb492f26d published; hosted CI running. Actual designated ChatGPT review requested in155comment7644002008; no verdict, bypass or production action claimed.

## Next action
- Task5.3: full verification recorded above; source/evidence published in155 and designated review requested. Next: address actual review/CI findings and owning authoring/admission integration as authority/schema dependencies arrive; do not duplicate Outbox or edit others' shared runtime files without coordination.

## Notes for the reviewer
- Issues128/127/124 retain coordination; stable Codex4 Learning API unchanged. No new env/service/flag/migration/event/gateway/CI/Platform changes.
