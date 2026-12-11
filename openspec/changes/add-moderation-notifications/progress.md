# progress.md — add-moderation-notifications

## Verified state
- Branch codex7/moderation-digest-bridge; base PR104 ad125958. Historical SQL acceptance/failed attempts remain preserved in the base progress and linked receipts; no grant was replayed.
- Member3 owns PR100 feature acceptance/receipts. Reused nine digest package files byte-for-byte from 63143596, with original contributor credited in dependency commit 11156617.
- No task checkbox/receipt changed. B02–B07 remain incomplete; Member3 B01 acceptance stays in PR100.

## Last session
- User assigned Codex7 Community/Moderation/Quiz; Notification Moderation is P0. Coordinated the two-new-file bridge boundary in PR100/PR104 and Issue94.
- Added DigestBatchStore implementing existing feature-private RunLock/BatchStore through the existing dedicated DigestSession, reservations, frozen evidence, recipient commit and primary recovery helpers.
- Added the owning digest inbox writer: one typed INSERT in the supplied transaction; existing helper retains recipient uniqueness/admission/version/commit ownership.
- Preserved exact native observation timestamps, full safe effect projection, same-count snapshot binding, uncertain-commit evidence and sanitized errors. Contention skips the run; foreign/lost leases fail closed.
- Both develop and PR104 baselines: GOTOOLCHAIN=go1.25.8 make test-quick PASS. Final GOTOOLCHAIN=go1.25.8 make test PASS after the contention correction (Go/vet/race, website tests/build, contracts and strict OpenSpec21/21).
- Five new bridge tests plus existing digest/PostgreSQL unit tests PASS; focused Go1.25.8 race and vet PASS after correction. Byte comparison confirms nine reused files unchanged.
- Focused agent review found contention error propagation; fixed with scheduler regression. Follow-up review reports no concrete findings. This is not cross-tool/human or remote acceptance.

## Broken or unverified
- New bridge owning PostgreSQL acceptance not run; session-double tests prove adapter wiring/replay, not SQL atomicity. Existing historical SQL receipts do not cover this new writer.
- PR104 coordination candidate00003 precision/schema/grants promotion remains outstanding; active startup still expects schema2. No SQL, schema version, runtime composition or deployment files changed.
- Genuine Auth directory and Problem/Quiz queue/count authority and producer acceptance remain external dependencies. PR114 still reports Counts unavailable. No production digest capability claimed.
- PR104 already conflicts with develop in shared owner files. Codex1 must reconcile/adopt shared dependencies; Codex7 has not edited platform/CI/CD or another owner's shared sources.

## Next action
- Draft PR126 to develop publishes bridge implementation eb97e4f6; final full verification PASS. Request Member3/Codex1 integration review. Adopt with PR100/PR104, then obtain actual owning SQL and source-service acceptance before activation.
- Continue M1-07/Quiz in priority order using existing changes/contracts; no new assessment/workflow engine. Keep incomplete runtime paths disabled.
