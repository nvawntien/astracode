# progress.md — extract-shared-smtp-transport

## Verified state
- Gate1 PASS and accountable Auth-owner Apply approval at f69ffeadf02363830749ea4c82b7e50f00ae4fd4 remain valid; no repeat approval requested.
- Immutable base ba3a36e152b8cfcfe0026142f94ea280f544c0fb; exception covers isolated SMTP only, no inherited Foundation merge or R10 import.
- Historical9f7949bc8fd82912cf1c864f305d1cd5f8243f5d had S01–S04 acceptance and pkg/Auth race/vet/quick/full/CI PASS; original four receipts preserved.
- Actual independent ChatGPT and Auth-owner implementation reviews REQUEST CHANGES at9f/dd652e69. S01/S02 retained; S03/S04 reopened, S05 pending: current2/5.

## Last session
- SMTP-R01: Auth mail adapter returns fixed transport/QUIT failure errors without raw cause/Unwrap; public failure response and observable QUIT failure preserved.
- Added synthetic greeting/DATA/QUIT sensitive-marker tests for both mail methods through AppError/HandleError/UnifiedLogger, including positive logging and accepted-DATA assertions.
- SMTP-R02: NewClient greeting failure uses existing classifier; tests cover421/554, unexpected/malformed/lost greeting and connection cleanup without SMTP commands.
- Actual technical/Auth reviews and approved S05 interpretation recorded in PR102 comment7521629813; not formal GitHub approvals or a technical PASS.
- S05 is pre-merge evidence completion only after all criteria/reviews/checks pass. Existing Gate2/merge/staging/archive/postmerge receipts unchanged; SMTP Archived still required before Email Delivery Apply.
- Renewed M0-14 host hold remains unreleased. No new local protocol/build/fixture tests; use ordinary hosted CI. Go source formatted only.
- Read-only Claude Code review failed OAuth before inspection; no cross-tool verdict claimed. Historical tests ran under the earlier valid host release.
- Prepared existing-design integration, bounded staging/rollback and transport handoff; no new framework or member changes.

## Broken or unverified
- First hosted corrected-source Auth run failed a logger-format assertion: merged M0-14 intentionally omits error values. Fixed the test to require an actual routed error record while retaining fixed-error/unwrap/privacy/public-response assertions; rerun pending. Historical9f is not proof of changed source.
- Focused independent re-review and final Auth-owner implementation acceptance remain mandatory; S03/S04/S05 unchecked.
- Shared CI reconciled via3e16d2f0; PR102 now mergeable and hosted checks resume, preserving both M0-14 steps. Deployment job exposes23 upstream native-fixture failures from the historical go.work binding; owner notified. Foundation merge remains prerequisite.
- No human Gate2/last-push approval, protected merge, controlled staging, archive or postmerge receipts. Local transcripts are not managed/mailbox evidence.

## Next action
- Verify corrected exact head through hosted CI; record actual check results and request focused independent/Auth re-review against that source.
- Obtain host release before any local quick/full rerun; no expired window reuse. Preserve existing namespaced receipts until actual new acceptance.
- Integrate only after Foundation's normal reviewed merge; no force-push or premature inherited merge. Bind staging request to actual immutable release/rollback identities after merge authority.

## Notes for reviewer
- Only SMTP-owned package/adapter tests and existing SMTP documentation/accounting change. All other tasks, frozen contracts, Accepted ADRs and historical evidence intact.
