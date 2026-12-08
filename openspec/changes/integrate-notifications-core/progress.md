# progress.md — integrate-notifications-core

## Verified state
- 0/7 tasks complete; full Integration Gate1/Apply remains pending. I03 stays unchecked.
- Early-I03 authorization PR95 comment7513291278; actual focused REQUEST_CHANGES at6ca46d06 recorded in comment7517200228, not a formal GitHub review.
- Corrected source-only checkpoint e4da164f5a67e2170a7814f2ee3e00c1ca68711d supersedes6ca46d06 usage; review the cumulative three Auth/test files.
- Schema2, RESTr1, shared Go ports, accepted ADRs/events and member branches/task receipts unchanged.

## Last session
- Added opt-in credentialScope guard: COOKIE_LOCK validation immediately before fetch; hold through headers/awaited cancellation, release before refresh.
- Scoped refresh reacquires lock and checks originating scope/API epoch/retry ownership before intentional retirement; stale foreign transitions cannot refresh replacement sessions.
- One10s budget covers lock waits/request/refresh/body, earlier caller abort wins; timer/listener cleanup and no nested scoped Auth writer locks.
- Deterministic two-realm mutations, delayed admission, header/body split, cancellation/timeout and delayed401 refresh cases PASS.
- Focused website command: npm test -- --run tests/notification-credential-source.test.ts tests/auth-provider.test.ts tests/auth-login-workspace.test.ts tests/api-url.test.ts →48/48 PASS.
- npm run typecheck and npx eslint src/lib/api.ts src/components/AuthProvider.tsx tests/notification-credential-source.test.ts PASS.
- Permanent contracts/docs289 links, lifecycle52-task audit,76 validator tests and strict OpenSpec21/21 PASS; locked tooling env restored after missing temporary venv.
- Initial regression caught cross-realm abort misclassification; fixed with scoped AbortSignal reason. Test-mock callable typing corrected; final checks pass.
- Full local builds/integration/fixtures intentionally not rerun during M0-14 priority window; hosted CI is the full verification path.
- Earlier6ca46d06 quick/full/644 frontend/206 event evidence remains historical, not evidence for corrected source.

## Broken or unverified
- Asymmetric marker-write failure is reproduced: another tab retains old settled marker/scope after Auth fallback changes cookies. Local coordinationFault cannot invalidate that reader.
- Global fail-closed guarantee cannot coexist with unchanged Auth fallback availability under marker-only coordination. No invented detection, server binding or Auth write rejection added.
- Live acceptance requires explicit policy for this failure plus actual browser evidence. Truly external unannounced HttpOnly changes also remain uncovered.
- Focused independent implementation review pending; Problem historical-detail owner and all public-route/runtime/lifecycle gates remain.

## Next action
- Verify corrected exact-head hosted CI; hand Member4 the updated credentialScope example and source-only adoption, preserving their feature work.
- Member4 can use deterministic/mocked integration; no unsafe live-boundary acceptance or automatic mutation retry inferred.
- No resource execution, whole-Foundation import, feature implementation, merge, staging, archive or activation.

## Notes for reviewer
- No new framework or wire contract; existing interface remains capture/isCurrent/subscribe. Three-source-file cumulative handoff only.
