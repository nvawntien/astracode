# progress.md — integrate-notifications-core

## Verified state
- 0/7 tasks complete; full Integration Gate1/Apply remains pending. I03 remains unchecked.
- Actual Orchestrator early-I03 source/browser authorization: PR95 comment7513291278; not a formal GitHub review.
- Source-only immutable Auth handoff: 6ca46d06af48d056387b900944f2781206e08f2b, exactly three frontend files.
- Schema2, RESTr1, shared Go ports, accepted ADRs/events, member branches and task receipts unchanged.

## Last session
- Implemented useAuth().notificationCredentials with capture/isCurrent/subscribe, existing operation/session ownership and cookie serialization.
- Retire before login/logout/refresh/logout-all/password authority changes; reconcile /me before fresh scope; reject stale renders/results/retries, changed roles and unmounted providers.
- Approved shared nonsecret marker/Web Locks boundary includes locked initialization/recovery and synchronous reads; unsupported coordination fails closed for Notification while preserving Auth.
- Deterministic two-API-realm/storage/lifecycle tests; no actual multi-browser or managed acceptance claimed.
- GOTOOLCHAIN=go1.25.8 make test-quick and make test PASS, including existing Auth and Notification tests/race/vet.
- Website npm test PASS26 files/644 tests; typecheck/build PASS; lint PASS0 errors/six pre-existing warnings.
- Locked206 events/archive-independence and76 contract/lifecycle tests PASS; strict OpenSpec21/21 PASS.
- Test-driven corrections: synchronous startup behavior, explicit identity validation and serialized marker initialization; final suites pass.

## Broken or unverified
- Focused independent implementation review of this shared Auth handoff remains required; no fabricated review or approval.
- Unannounced HttpOnly replacement outside cooperating app coordination is unobservable; stronger server binding needs separate review.
- Actual browser/live UI acceptance, Problem historical-detail owner approval and public route integration remain gated.
- Inbox corrected SQL/actual Realtime SQL source remains member-owned before selectors/resource requests.

## Next action
- Verify exact-head hosted CI; provide source-only handoff to Member4 for focused review/adoption and own UI tests.
- Keep every Integration task unchecked; no whole-Foundation import, routes, resources, merge, staging, archive or activation.

## Notes for reviewer
- Existing design contains concrete usage and honest browser boundary; no new contract/framework or member feature implementation.
