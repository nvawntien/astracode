# add-contests progress

## Verified state
- Accepted parent PR1161dc6b17dead94bb0f15762c3dd4a213a33945cf1 retains its genuine scoped ChatGPT PASS; it remains unmerged on the common ADR pin. No review/merge is inferred for this new statement source.
- This statement increment is isolated on feature/contest-statement-access from accepted1dc6b17d, independent of rating engine/RATING-R01. Existing tasks1.1–1.5/2.1/2.3/3.4 remain accepted; new owning seam task3.7 is implemented and tested.
- Baseline and final Contest unit/race/readonly/tagged tests PASS. Boundary tests cover one nanosecond before start, exact start/end, post-end, closure, unregistered/foreign/pending selections, caller/binding validation, corrupt evidence and cancellation.
- Actual PostgreSQL15.6/Goose3.30:20named owning Authority/Scheduler/Lifecycle/Statement/Runtime suites plus12Authority subtests PASS,0executed skips; owning Up/no-op Up and fixture cleanup verified. New source checks statement access before/after closure and finalization with no rating dependency, exclusive-end denial for NEW submissions and original admission recovery.

## Last session
- Orchestrator explicitly chose registered read-only access from starts_at inclusive without post-end expiry, subject to current authentication/account/Problem restrictions. Recorded1297644320908 and existing delta/API contract. No automatic unhide/publication, testcase/reference exposure or hidden-problem practice authorization.
- NewStatements(store).AuthorizeStatement binds current confirmed user/contest/int64problem selection, immutable registration, primary observation time, confirmed start/Contest end and registered-from-start policy. No results/rating query, remote call, admission write or public Contest statement handler.
- Problem must separately check current verified account/content eligibility on every read; the private workload label is not a credential. Native registration/workload ACL remains Codex1-owned, public statement route/DTO remains Codex8-owned, frontend remains Codex3-owned.
- Fixed actual PostgreSQL transaction error translation to preserve ErrForbidden. The first real SQL run exposed unavailable being returned for a valid unregistered denial; the correction is two owning-store lines and the failed log remains retained.
- Existing current-account Auth ResolvePublicUser by VERIFIED claims.Username rejects inactive/suspended accounts; Codex8 must verify returned user_id equals original verified claims.UserID. This current-access path is not historical rating eligibility. No Auth code or shared schema/gateway edited.
- Source/test logs retained under task-private home cache codex5-statement-{module,sql}.log. Controlled private snapshot evidence is test-only, not actual native/gateway/browser acceptance.

## Broken or unverified
- Common inherited ADR0007 whole-file Notification pin remains for Codex1 reconciliation; preserved amendment/checker/other hashes unchanged. Latest full make test failed there on R01 branch; new statement full/hosted verification remains to record before merge.
- Real Problem/Submission native registration, official schema promotion and browser participation are pending owning integrations. Source PR157326823a4 supplies the approved complete Submission snapshot; no second snapshot store or cross-service internal-package import.
- Rating historical eligibility/UUID profile visibility remain actual Codex9/Codex1 dependencies. Current account lookups cannot authorize frozen ratings. PR156 R01 fix is separatef7c2a5ba; no engine redesign or fixture runtime activation.
- No shared CI/deployment/Azure lifecycle/S3/benchmark/production/release changes or real two-learner demo claim. Accepted parent/schema/green exact-head review sequence remains required.

## Next action
- Publish the isolated statement seam with exact constructor/DTO for Codex8/Codex1 and request focused source review. Consume registered native adapters and owning public participation handler rather than implement another Problem path.
- Keep core/native/migration/full-journey tasks open until real create/schedule/register/submit/Judge/finalize/rate/results/profile/history and later-rejudge correction are executed through owning dependencies.
