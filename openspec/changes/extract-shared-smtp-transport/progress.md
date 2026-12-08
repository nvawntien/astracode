# progress.md — extract-shared-smtp-transport

## Verified state
- Gate1 PASS and accountable Auth-owner Apply approval at f69ffeadf02363830749ea4c82b7e50f00ae4fd4 remain valid; no repeat approval requested.
- Immutable base ba3a36e152b8cfcfe0026142f94ea280f544c0fb; exception covers isolated SMTP only, no inherited Foundation merge or R10 import.
- Historical9f7949bc8fd82912cf1c864f305d1cd5f8243f5d had S01–S04 acceptance and pkg/Auth race/vet/quick/full/CI PASS; original four receipts preserved.
- Orchestrator confirms independent SMTP-R01/R02 technical re-review PASS at33b29c87855804b17c108e20369b29692afbf445. Final Auth-owner acceptance remains pending; historical REQUEST_CHANGES at9f preserved. Current2/5 pending renewed acceptance.

## Last session
- SMTP-R01: Auth mail adapter returns fixed transport/QUIT failure errors without raw cause/Unwrap; public failure response and observable QUIT failure preserved.
- Added synthetic greeting/DATA/QUIT sensitive-marker tests for both mail methods through AppError/HandleError/UnifiedLogger, including positive logging and accepted-DATA assertions.
- SMTP-R02: NewClient greeting failure uses existing classifier; tests cover421/554, unexpected/malformed/lost greeting and connection cleanup without SMTP commands.
- Actual technical/Auth reviews and approved S05 interpretation recorded in PR102 comment7521629813; not formal GitHub approvals or a technical PASS.
- S05 is pre-merge evidence completion only after all criteria/reviews/checks pass. Existing Gate2/merge/staging/archive/postmerge receipts unchanged; SMTP Archived still required before Email Delivery Apply.
- Host hold remains. Added one SMTP-branch-scoped job to existing CI for exact-head Go1.25.8 make test-quick/full with logs and30min bound; existing check/receipt semantics unchanged. No new publisher/deployer or local heavy test.
- Read-only Claude Code review failed OAuth before inspection; no cross-tool verdict claimed. Historical tests ran under the earlier valid host release.
- Prepared existing-design integration, bounded staging/rollback and transport handoff; no new framework or member changes.

## Broken or unverified
- Current5a42d68 hosted component/native checks PASS; added quick/full job failed in Submission cold race-peer startup (46s,30s readiness). Removed extra compiler throttling and added compile-only peer prerequisite; actual tests/deadlines unchanged, rerun pending.
- Technical and accountable Auth-owner implementation PASS at33b29c are explicitly supplied; owned SMTP source/tests unchanged. Fresh overall quick/full acceptance still pending; S03/S04/S05 unchecked.
- Merged approved develop55d86739 normally; adopted Codex1 reviewed source689c46e1 ascc98006b (two test files only beyond previously tested GitHub merge tree). No R10/member branch import; await overall CI. Foundation merge remains lifecycle prerequisite.
- No human Gate2/last-push approval, protected merge, controlled staging, archive or postmerge receipts. Local transcripts are not managed/mailbox evidence.

## Next action
- Verify exact-head hosted checks and new quick/full job; restore affected tasks only with actual acceptance and existing namespaced receipts. Final Auth implementation review requested; no repeated Gate1/Apply.
- Preserve shared-host hold and historical receipts; no extra local verification window needed for hosted verification. No S05 completion before all technical/Auth evidence.
- Integrate only after Foundation's normal reviewed merge; no force-push or premature inherited merge. Bind staging request to actual immutable release/rollback identities after merge authority.

## Notes for reviewer
- Only SMTP-owned package/adapter tests and existing SMTP documentation/accounting change. All other tasks, frozen contracts, Accepted ADRs and historical evidence intact.
