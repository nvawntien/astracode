# Community Quiz draft persistence

## Current scope
- Task8.4 draft-only owning persistence, from PR181 8614e22e plus develop via 6105a093. All parent source/provenance retained.
- NewQuizDraftStore(primary *sql.DB).Save(ctx, verifiedAuthorID, quizID, expectedRevisionID, QuizRevision) implements outbound.QuizDraftStore.
- Application/HTTP remains Codex7. Caller supplies verified author identity and server-issued canonical identities, never browser ownership claims.
- Empty expected revision creates revision1. Update requires exact current draft and next revision number. Identical retries compare original payload and predecessor identity.
- Author then content then Quiz locks, existing immutable NewQuizRevisionWriter, same transaction for anchors/payload/pointer. No admission, precheck or approval creation.
- Hidden/deleted/non-DSA/foreign content and live submitted revisions deny edits. Existing published/current-review pointers remain retained.

## Evidence
- Go1.25.8 make test-quick PASS, 39 strict OpenSpec items. Problem module tests/race/vet passed.
- TestQuizDraftPostgres PASS against disposable PG15.6, non-owner problem_fixture, existing released schema and externally installed lifecycle4–7/Quiz candidate. No runtime DDL.
- Actual create/update, concurrent identical retry, foreign identity, stale revision, changed payload, skipped revision, hidden/deleted denial, immutable collision rollback and cancellation checked.
- Synthetic admission used only to verify real live-review edit rejection. No authoritative eligibility or product demo inferred.
- NODE_OPTIONS=--no-experimental-webstorage Go1.25.8 make test PASS:915 frontend tests/48 files, build, Go/race/vet, Compose and39 strict OpenSpec items. Existing frontend lint warnings remain. Logs: home-cache quiz-draft-full.log and quiz-draft-sql/tests.log.

## Dependencies
- Reuses lifecycle4/5 and Quiz candidate is_hidden. Codex1 owns official promotion, startup checks and runtime grants. No new migration/config/proto/event/route.
- Runtime needs SELECT/INSERT on anchors/revisions/author locks and UPDATE on draft pointers, with existing immutable guards. No DDL/TRUNCATE or trigger bypass.
- Issue128 draft boundary7650210099 and separate admission adoption7650229804. Task8.4 remains open for full owning workflow/runtime.
- PR198 owned source74fc1039e84de23143e5d4cee4a26ab4647d37aa. SOURCE READY, designated review and hosted CI pending. Not MERGED, STAGED or DEMO VERIFIED.
