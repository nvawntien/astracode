# progress.md — add-community-submission-lifecycle

## Verified state
- Isolated branch codex8/review-supersession-20261211, continuing PR114 receipt a77c5efc; current develop9b3c1f7c is an ancestor.
- Baseline `make test-quick` PASS (16/16 strict OpenSpec); installed default Go1.27.0-X:nodwarf5 and Node25.9.0 differ from repository prerequisites.
- Owning Problem `GOTOOLCHAIN=go1.25.8 go test ./...`, `go vet ./...`, `go test -race ./...` PASS.
- Focused `TestReviewSupersedeAtomicityAndReplay` (Problem/Quiz) and `TestReviewSupersedeRollbackEvenWhenIgnored` (10 cases) PASS on Go1.25.8.
- `TestReviewSupersedePostgres` compiles and SKIPS without the existing opt-in fixture; no actual SQL PASS.
- Existing20/23 tasks remain complete;6.3–6.5 stay open. Scoped independent Codex supersession source review PASS; no runtime acceptance inferred.

## Last session
- Continued task6.4 with explicit transactional supersession of the exact current live frozen review, reservation release, rollback latching and retired-review outcome/replay binding.
- Retains revision/dataset/claim evidence, public/current pointers and publication bytes; creates no decision, event, replacement cycle or timeout policy.
- Added existing-fixture PostgreSQL scenarios for precheck/Pending/claimed retirement, queue exclusion, retention, replay and terminal conflict; unexecuted.
- Codex1 integration dependency handoff: PR112 comment7623600143; current source update: PR114 comment7623689764.

## Broken or unverified
- Full `make test` PASS: Go test/vet/race,627 website tests,Next build,Compose and16/16 strict OpenSpec; existing frontend lint warnings remain. New-head hosted CI pending.
- D01 Auth, D02 Submission, D04 freshness/TrackAccess and D06 trusted Judge contracts remain pending; successful admission/precheck/Counts remains unavailable.
- Complete writer/backfill/canonical publication cutover, actual owning SQL/private transport/runtime grants/security and lifecycle acceptance remain outstanding.
- Frozen83-input manifest and earlier consumed grants remain historical and unchanged; they do not enroll or authorize this successor source/test.

## Next action
- Publish the verified bounded increment on existing PR114 and supply its final commit/hosted check status to Codex1.
- Continue6.3–6.5 after the required contracts/coverage exist. Codex1 owns shared contracts/migration coordination and Notification tooling; Codex2 owns Platform/CI/CD.
- Keep shared CI/CD/infra, active migrations/schema pins, native/events/gateway and production configuration outside this increment.

## Notes for the reviewer
- Internal Supersede requires independently authorized explicit caller intent; no public registration or claim that unresolved execution has stopped.
- No new migration, environment variable, service registration, route, feature flag or deployment requirement in this increment.
- Smoke once an accepted fixture exists: create admitted current cycle, pass/claim it, explicitly supersede, verify reservation0/queue exclusion/unchanged history, replay same command, reject new command against terminal cycle.
- Prior accepted producer/history/dormant reviews and original failures remain in handoff.md and existing verification artifacts.
