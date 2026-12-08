# progress.md — add-notification-inbox

## Verified state
- Branch/worktree: feature/add-notification-inbox, astracode-add-notification-inbox; preserves Member2 HEAD5e830784 and approved DEV-READY base ba3a36e152b8cfcfe0026142f94ea280f544c0fb. Latest source:f7566279b26033c7b9473d8c248d1c0eca38b422 (includes correction30aae4e7).
- Bounded Gate1/Apply retained; standing local feature/test scope now covers assigned A01–A06 (PR95 comment7519537848);0/6 tasks complete. SQL/owner/lifecycle acceptance remains open, all checkboxes unchanged.
- Orchestrator exception permits only sequential Go1.25.8/GOMAXPROCS=2/go test -p=1 focused Inbox unit tests,60s timeout; M0-14 hold remains for race/full/build/fixture/broad checks.
- Round2 independent focused technical PASS at979cfd148024e977bc65a46753fd8735ee62f5e9 supplied by Orchestrator; INBOX-01–03 subject to actual SQL, INBOX-04 resolved. PR99 comment7519520475 records scope; no full Gate2 approval.
- Re-run ordinary commands from services/notification, prefix GOTOOLCHAIN=go1.25.8 GOMAXPROCS=2: go test -p=1 -count=1 -timeout=60s ./internal/application/usecase/inbox ./internal/adapter/inbound/http/handler/inbox → PASS both packages.
- Same prefix: go test -p=1 -count=1 -timeout=60s ./internal/adapter/outbound/persistence/postgres -run '^(TestInboxStore|TestInboxWorkerCleanup|TestMarkReadOwned|TestReadRecipientVersion)' → PASS; compiles live source but does not run SQL selectors.

## Last session
- INBOX-01: list/count each race independent insert/read; recipient lock, item mutation and version increment commit in one writer transaction, including intervening insert fixture; tied-date pages, beyond-total empty metadata and role-filtered count assertions prepared.
- INBOX-02: waiter actually dispatches FOR UPDATE; pg_blocking_pids proves blocker ownership before commit; latest version/count and original read_at/retry assertions retained;500ms role lock timeout unchanged.
- INBOX-03:5s cancellable workers/buffered results,2s cleanup joins, deferred rollback; cancellation never dispatches COMMIT, distinct lost-reply case proves durable COMMIT/read_at before retry. Prepared real lock-wait cancellation case; ordinary cleanup regressions PASS.
- INBOX-04: decode original bytes; vertical-tab/form-feed/Unicode-whitespace regression failed before fix (404 vs400), passes after; JSON whitespace accepted, duplicate/false/null/unknown/trailing rejection retained.
- Frozen DEV-READY port/entity/Actor/ticket/trust/REST/migration pins retained; git diff --check PASS. No backend source changed after reviewed979cfd14; current session records review/CI/acceptance preparation only.

## Broken or unverified
- INBOX-05 BLOCKED: Codex4 owns registration; no reviewed source-only Inbox supervisor handoff supplied yet. Direct coordination: PR95 comment7519521559. Standing policy7519537848 authorizes registered isolated contributor-machine fixtures, explicitly excludes held M0-14 host.
- TestInboxSnapshotConsistency and TestReadRetryAfterMutation NOT executed. No Foundation/mock/skipped test counts as Inbox SQL acceptance; final registered supervisor/source pins, applicable resource authority and eligible machine remain required. No invocation or cleanup receipt exists.
- A04 stays exclusively Member4 on feature/add-notification-inbox-a04-ui; UI/live Auth scope, Problem historical-detail and public integration evidence remain external-owner gates. No UI/AuthProvider/lib/api/router/gateway/migration/central-ledger changes.
- Reviewed979cfd14 hosted CI48077090270 and OpenSpec48077090386 PASS, including Notification tests/vet/race and contracts. Local race/quick/full/broad checks remain held. Hosted general/ Foundation SQL is not Inbox acceptance; Gate2/F-READY remain open.

## Next action
- Adopt reviewed two-selector/final-TCP central handoff only. Under policy7519537848, use1CPU/512MiB/tmpfs/loopback/300s registered fixture on eligible independent machine, source/capacity/lock/opt-in pinned; no redundant ordinary approval. Current shared host is ineligible until release/exception.
- Member4 exact UI source/commands/results requested in Issue96 comment7519366653; UI remote remains at authorized basee2631dc4, no implementation evidence supplied. Preserve unavailable detail/live scope gates; do not take over UI.
- M1-03/PR92 suspended, worktree/branch/evidence/gates untouched (observed clean9f0fc34a); no staging/Azure/merge/force-push/deploy/activation/archive authorized.

## Notes for reviewer
- SHA256 inbox.go:7dd01e8a0bef9f8fcb27288832368f1a3770399613e6345cd0e0e6f089f24192; inbox_read.go:b3fc7840577ae228491ab13f4ee153fd04de9922b4a28233ecb92be951336f83 (unchanged stores).
- SHA256 inbox_live_test.go:cff2ca108ede50d6dc790462b4eabeb0b9de33b2f17ed94f485a367b692d806e; inbox_read_live_test.go:658031192cb4ab3d282304e2c5ed28b4bea3aab6831056e9a85ddda484cb5030.
- Inherited supervisor SHA256 a444ca058bab1cfde512d86d3b455799dd05cc06920dae7581cbb5ce563c0d08 is NOT final/registered. Goose00001:e8129b378aadc48d6f7e960ad646d4e5526033ea14884967b167941337d0ea4a;00002:c724c3e7ef0a3df34e23d6f3a5c6ce37cc4b23ba3c7dbf8f062eedbac49d534e; fixture-roles.sql:056b22b66c834e9a50f0fcbf612ab099750c862d316c3acd2b3f0835b7071304.
