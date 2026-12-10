# progress.md — add-notification-inbox

## Verified state
- Authoritative branch/worktree: feature/add-notification-inbox / /home/vantien/Projects/go/astracode-add-notification-inbox. Adopted reviewed PR119 head6c718693 by fast-forward, preserving every contributor/Core/A04/correction commit; no history rewrite.
- A01–A03 accepted/complete (3/6), independent backend PASS supplied by Orchestrator atb6aba930; actual SQL sourced4c5c012 unchanged. TestInboxSnapshotConsistency + TestReadRetryAfterMutation:2groups/16subtests/PASS/no skips; supervisor11.798272s, preflight through independent cleanup69.863904s. Original evidence/postgres-d4c5c012/README.md and consumed grant preserved; no SQL replay.
- Accepted A05 backend TestInboxFrozenRESTConformance:41registered examples/19real HTTP paths/all6kinds/no-store. Backend, migrations, SQL tests and accepted receipts unchanged.
- Adopted source660164c0 / evidence6c718693: CI48588079206 SUCCESS, actual checkout04a337019fea221c9fc7b6b3a2aa3ea1dd62536a/treea16f55f36fb3b9cdc007b44cadd32c2606762f02 equals adopted head tree.723frontend tests/30files (55Notification +41Core), typecheck/lint/format/gateway contract/Next production build23pages PASS; Go unit/race/vet/contracts/all active jobs PASS. Conditional release skip supplies no acceptance.
- Original A04 Codex10 source PASS7592143833 and correction-focused PASS7592353830 preserved; no repeat accepted review. Core adoption46ecf40c frome080a0c6 retains exact accepted812d4b9d blobs; Member4 adoption9a1c741c from928a23ff plus879ab396/660164c0 corrections preserved.

## Last session
- Executed Codex2 bounded InboxView request PR112 comment7592477451 under actual user continuation; no new semantics or shared ownership.
- Inbox(props) retains useNotificationInbox and delegates to exported InboxView({inbox: NotificationInboxController}); rendering/loading-more stay in the view. Adopted exact central92df7813 Inbox.tsx adjustment: standalone retains main, shared view uses section to avoid nesting main inside Header. Added view landmark assertion; hook/API/version/cancellation/pagination unchanged.
- Added focused existing UI regressions for one parent controller/subscription across count display/read/refresh/view remount, supplied-controller pagination and pending presentation without independent API/state authority.
- New-head824ac233 hosted CI48591679083: typecheck/lint/format PASS; shared-controller regression PASS; pagination regression failed only incorrect expected existing label (Loading… vs Loading more…). Corrected the test to preserve actual UI wording;725tests/724passed at first run, build skipped, no false PASS. Strict OpenSpec48591679069 PASS. Corrected-head hosted tests/build pending; no local build/resources.
- PR99 is the sole authoritative child PR. Normal push824ac233 preserved6c718693 ancestry; GitHub marks PR119 MERGED. Confirmed origin ancestry before deleting the clean legacy campaign/codex3-inbox local/remote branch/worktree; review/CI/commits remain preserved. No new branch or PR.

## Broken or unverified
- A04–A06 stay unchecked. New InboxView source needs actual hosted frontend checks and focused changed-source review; accepted A04/Core/corrections are not reopened.
- Codex2 owns actual Header/AppShell/provider/EventSource/runtime composition and joint REST/SSE/browser/credential/reconnect/read/count acceptance. Feature view supplies the single-controller seam only.
- Codex8 owns historical detail contract/server; safely unavailable behavior remains. Its absence does not block isolated Inbox/Realtime development.
- Realtime97b1ae91/C01–C04, accepted C05 PostgreSQL and reviewed C06 wrapper/tagged compilation preserved; C05 full acceptance needs actual F-READY/dependencies; C06 additionally requires final-source measurement authority. No fixture repeated.
- Local make test-quick/full remains unexecuted under resource hold; hosted component checks do not establish live SQL/SSE/browser/staging/release acceptance.

## Next action
- Deliver exact seam commit directly to Codex2 via PR99/PR112; run owning-head hosted checks and request review only for new seam/tests. Consume actual integrated tree for joint verification when supplied.
- Coordinate actual shared-tree adoption/joint verification with Codex2; preserve completed PR119 consolidation/retirement and source/review/CI links.
- Preserve backend/SQL/Core/A04 evidence; do not edit Header/AppShell/provider/runtime, canonical specs or shared ledgers; no protected merge, deployment, staging, archive, tag or activation without actual prerequisites.

## Notes for the reviewer
- New seam scope is only Inbox.tsx, existing notifications-ui.test.ts and own progress; central92df7813 source adopted only the exact feature file. No new dependency/subscription/business state/route/contract; source-only review/CI pending and prior accepted evidence preserved.
