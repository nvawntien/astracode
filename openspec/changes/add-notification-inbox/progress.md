# progress.md — add-notification-inbox

## Verified state
- Branch/worktree: feature/add-notification-inbox, astracode-add-notification-inbox; preserves Member2 HEAD5e830784 and approved DEV-READY base ba3a36e152b8cfcfe0026142f94ea280f544c0fb. Source correction:30aae4e76233f4926c736e44aea1ed7bde0a635a.
- Bounded Gate1/Apply retained;0/6 tasks complete. A01–A03 implementation prepared; SQL/owner/lifecycle acceptance remains open, all checkboxes unchanged.
- Orchestrator exception permits only sequential Go1.25.8/GOMAXPROCS=2/go test -p=1 focused Inbox unit tests,60s timeout; M0-14 hold remains for race/full/build/fixture/broad checks.
- Baseline ordinary application/handler and repository tests PASS; reviewed HEAD hosted CI47961783129/OpenSpec47961782995 success. No local quick/full run.
- Final ordinary commands from services/notification, prefix GOTOOLCHAIN=go1.25.8 GOMAXPROCS=2: go test -p=1 -count=1 -timeout=60s ./internal/application/usecase/inbox ./internal/adapter/inbound/http/handler/inbox → PASS both packages.
- Same prefix: go test -p=1 -count=1 -timeout=60s ./internal/adapter/outbound/persistence/postgres -run '^(TestInboxStore|TestInboxWorkerCleanup|TestMarkReadOwned|TestReadRecipientVersion)' → PASS; compiles live source but does not run SQL selectors.

## Last session
- INBOX-01: list/count each race independent insert/read; recipient lock, item mutation and version increment commit in one writer transaction, including intervening insert fixture.
- INBOX-02: waiter actually dispatches FOR UPDATE; pg_blocking_pids proves blocker ownership before commit; latest version/count and original read_at/retry assertions retained;500ms role lock timeout unchanged.
- INBOX-03:5s cancellable workers/buffered results,2s cleanup joins, deferred rollback; cancellation never dispatches COMMIT, distinct lost-reply case proves durable COMMIT/read_at before retry. Prepared real lock-wait cancellation case; ordinary cleanup regressions PASS.
- INBOX-04: decode original bytes; vertical-tab/form-feed/Unicode-whitespace regression failed before fix (404 vs400), passes after; JSON whitespace accepted, duplicate/false/null/unknown/trailing rejection retained.
- Frozen DEV-READY port/entity/Actor/ticket/trust/REST/migration SHA256 pins all match; git diff --check PASS. Only4 Inbox source/test files changed, plus this progress receipt.

## Broken or unverified
- INBOX-05 BLOCKED: central shared-file handoff requested in PR95 comments7519186859/7519301903; no harness edits/adoption yet. Proposed exact two selectors + PR104 final-TCP readiness, omit Foundation version/down roundtrip for populated Inbox slice.
- TestInboxSnapshotConsistency and TestReadRetryAfterMutation NOT executed. No Foundation/mock/skipped test counts as Inbox SQL acceptance; final supervisor hash/source and separate exact resource/cleanup-window authorization remain required.
- A04 stays exclusively Member4 on feature/add-notification-inbox-a04-ui; UI/live Auth scope, Problem historical-detail and public integration evidence remain external-owner gates. No UI/AuthProvider/lib/api/router/gateway/migration/central-ledger changes.
- Race, make test-quick/full, contracts/lifecycle/OpenSpec broad checks and exact corrected-head CI remain pending under the resource hold; independent review/Gate2/F-READY unpublished, no task completion claimed.

## Next action
- Central owner registers exact two SQL selectors through reviewed minimal handoff; pin resulting source/supervisor/migrations/grants, then obtain separate PostgreSQL authorization before any fixture.
- Request Member4 exact UI source/evidence through Issue96; preserve unavailable detail and live scope limitations. Independent review of corrected backend source requested via PR99.
- M1-03/PR92 suspended, worktree/branch/evidence/gates untouched (observed clean9f0fc34a); no staging/Azure/merge/force-push/deploy/activation/archive authorized.

## Notes for reviewer
- SHA256 inbox.go:7dd01e8a0bef9f8fcb27288832368f1a3770399613e6345cd0e0e6f089f24192; inbox_read.go:b3fc7840577ae228491ab13f4ee153fd04de9922b4a28233ecb92be951336f83 (unchanged stores).
- SHA256 inbox_live_test.go:17ea7e6825a8a617db5e9326bdf0699b99c34f8295376775bd419bebc74f19c8; inbox_read_live_test.go:658031192cb4ab3d282304e2c5ed28b4bea3aab6831056e9a85ddda484cb5030.
- Inherited supervisor SHA256 a444ca058bab1cfde512d86d3b455799dd05cc06920dae7581cbb5ce563c0d08 is NOT final/registered. Goose00001:e8129b378aadc48d6f7e960ad646d4e5526033ea14884967b167941337d0ea4a;00002:c724c3e7ef0a3df34e23d6f3a5c6ce37cc4b23ba3c7dbf8f062eedbac49d534e; fixture-roles.sql:056b22b66c834e9a50f0fcbf612ab099750c862d316c3acd2b3f0835b7071304.
