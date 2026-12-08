# progress.md — integrate-notifications-core

## Verified state
- 0/7 tasks complete; full Integration Gate1/Apply pending. I03 remains unchecked.
- Early-I03 authority PR95 comment7513291278; latest actual independent REQUEST_CHANGES at e4da164f/bbc92a7e recorded in comment7517564851, not a formal GitHub review.
- Source-only correction: 8bec20c6a749da5a7c8d7ffd1d9631fcb10cd6b6, exactly lib-api plus one regression test file; unchanged credentialScope usage.
- Frozen schema2/RESTr1/Go interfaces/ADRs/events, member branches and task evidence unchanged.

## Last session
- Restricted shared refreshInFlight publication and cleanup to ordinary Auth/API refreshes; scoped attempts retain their request-owned admission/cancellation.
- New regression first reproduced failure: cancelled scoped refresh suppressed the ordinary refresh (one request instead of two).
- Corrected regression proves a pending scoped attempt cannot supply an ordinary401 result; after scoped cancellation, two ordinary callers share one independent refresh and both retry successfully.
- Existing cookie lock continues serializing writers; no nested lock, new retry policy, source interface or Auth behavior change.
- Focused command: npm test -- --run tests/notification-credential-source.test.ts tests/auth-provider.test.ts tests/auth-login-workspace.test.ts tests/api-url.test.ts →49/49 PASS.
- npm run typecheck and npx eslint src/lib/api.ts tests/notification-credential-source.test.ts PASS.
- Heavy local builds/integration/fixtures not rerun during renewed M0-14 priority window; ordinary hosted CI provides full exact-head checks.
- Prior dispatch/refresh-admission/cancellation corrections remain intact; historical e4da164f tests/CI are not reused as proof of this new source.

## Broken or unverified
- Focused shared Auth implementation technically accepted at8bec20c6/reviewedf1a58698; actual PASS recorded in PR95 comment7517797371, not formal GitHub approval. Current shared test/standing prep does not complete I03/I04.
- Asymmetric writer-only marker failure remains outside the bounded guarantee; no global fail-closed safety or real-browser acceptance inferred.
- Problem historical-detail ownership and all public-route/live/runtime/lifecycle gates remain unchanged.

## Next action
- Publish exact source-only handoff and hosted evidence; members preserve their own implementation/ledger and adopt only reviewed source corrections.
- Respect the renewed host window until Codex1 releases it. No unrelated resource gate, feature implementation, merge, staging, archive or activation.

## Notes for reviewer
- Shared refresh slot belongs only to ordinary callers. Scoped requests still reacquire/revalidate under COOKIE_LOCK, retire before their own refresh and never replay obsolete scope.
