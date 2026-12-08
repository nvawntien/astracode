# progress.md — add-notification-inbox

## Verified state
- Branch/worktree: feature/add-notification-inbox / astracode-add-notification-inbox. Member2 HEAD5e830784 and approved DEV-READY baseba3a36e preserved; tested immutable source:d4c5c012e63f9db9aaed6d3b8885d6035270ba1c.
- A01/A02/A03 complete (3/6), matching child checkboxes and namespaced task receipts. A04/A05/A06 remain incomplete; no full Gate2 claim.
- Independent backend acceptance PASS atb6aba930 supplied by Orchestrator: A01–A03 and INBOX-01–05 resolved in reviewed scope; actual SQL/resource/independent cleanup accepted. No full Gate2; accepted implementation and SQL assertions unchanged.
- Actual owning SQL: TestInboxSnapshotConsistency and TestReadRetryAfterMutation PASS, all16 subtests/no skips. Supervisor11.798272s including cleanup; preflight through independently verified cleanup69.863904s (<300).
- Original receipt/logs/pins/window/cleanup evidence: evidence/postgres-d4c5c012/README.md. Observed PG15.6/1CPU/512MiB/tmpfs/loopback, frozen schema2; no other SQL groups or migration down/reapply.

## Last session
- Added only Inbox-owned contract_test.go: validates registered artifact hashes through existing publication/archive registry,41 request/response examples and19 actual Inbox response paths against frozen JSON Schemas, including all6 notice kinds and no-store. Existing Go dependencies only; external schema loading denied.
- Actual new check: services/notification, GOTOOLCHAIN=go1.25.8 GOMAXPROCS=2 go test -p=1 -count=1 -timeout=60s ./internal/adapter/inbound/http/handler/inbox -run '^TestInboxFrozenRESTConformance$' -v → PASS0.012s. Initial test-loader inline-SSE assumption corrected; no backend defect found or implementation change.
- Problem/SSE candidate examples are schema checks only, not owner/server/browser/live acceptance. Prior accepted SQL was not repeated; consumed shared-host exception remains closed.
- Adopted Central CI-only descendant8cca12aa per PR95 comment7521823457/Issue96 comment7521911290; normal merge preserves local test commit1433b161 and all remote/member commits. No Foundation/develop runtime/history import or protected merge.

## Broken or unverified
- CI structural integration PASS: unique-key YAML; semantic delta exactly two upstream M0-14 steps; Notification module matrix/separate contracts job preserved; merge-tree clean against develop55d86739. Current exact-head hosted results must be verified after push; historical green checks are not current-head evidence.
- A04 remains exclusive Member4; remote UI refdf123fff contains only the central CI patch above basee2631dc4, no UI contribution/evidence handoff. Issue96 updated with actual backend SQL readiness; live Auth/browser/Problem-detail/public integration and joint A05 criteria remain real gates.
- A05 backend SQL/HTTP and frozen-example/schema conformance evidence supplied, but UI/least-privilege/remaining joint verification is not blanket-complete. A06 full quick/full/race/contracts/OpenSpec/current CI and independent complete Gate2 remain pending; current broad shared-host hold resumes after consumed one-shot exception.

## Next action
- Inspect actual current-head hosted checks for the reconciled branch; correct substantive failures with owning coordination while preserving every accepted backend/SQL assertion. Do not repeat accepted SQL without a real reason/applicable authority.
- Coordinate Member4 actual source/tests/limits and complete remaining joint A05/A06 criteria before full Gate2. Standing permission covers eligible contributor-machine operations; any new shared-host fixture needs applicable authority, not reuse of the consumed exception.
- M1-03/PR92 suspended and untouched; no merge to protected branches/force-push/staging/deployment/activation/archive/Azure/self-approval.

## Notes for reviewer
- SHA256 stores: inbox.go7dd01e8a0bef9f8fcb27288832368f1a3770399613e6345cd0e0e6f089f24192; inbox_read.go b3fc7840577ae228491ab13f4ee153fd04de9922b4a28233ecb92be951336f83.
- SHA256 live tests: inbox_live_test.go cff2ca108ede50d6dc790462b4eabeb0b9de33b2f17ed94f485a367b692d806e; inbox_read_live_test.go658031192cb4ab3d282304e2c5ed28b4bea3aab6831056e9a85ddda484cb5030.
- Adopted supervisor d7dbb009ab0a5ddd4b388ffaacd1503355f8c8ef2d2ed0c31cd8d2d4727ee06d; safety61b51530ef8edb4bd5498ea14daae79b73f865cb90f064134e9169634e6e9609 match authorized5ec244fc. Frozen migration/grant hashes and exact image identity are in the preserved original receipt/preflight; no contracts or schema changed.
