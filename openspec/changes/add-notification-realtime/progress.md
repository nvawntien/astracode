# progress.md — add-notification-realtime

## Verified state

- Branch `feature/add-notification-realtime`, separate worktree `D:/Cloud/astracode-realtime`. Issue #98 and draft PR #101 authorize bounded C01–C04 Apply. DEV-READY `ba3a36e` and implementation ancestor `b058120` are intact. F-READY remains unpublished.
- C01 remains complete with implementation `0377656` and evidence `509ed21`. C02 implementation `fb82c8a` is intact and remains unchecked pending actual owning PostgreSQL isolation evidence.
- C03 local implementation and deterministic verification passed. C03 remains unchecked pending C02 acceptance. Its completion receipt stays pending.

## Last session

- Added the isolated REST r1 SSE handler. It validates ticket/query/Origin and reserves capacity before the initial snapshot. It emits retry/snapshot/change/heartbeat frames and rechecks the shared original-session policy before output. Bounded setup/read/write deadlines and subscription cancellation cover stalled clients and dependency failure.
- `TestStream*` covers ticket expiry during admission, exact pre-header errors, Origin and capacity, expiry/revocation during snapshot and heartbeat, unchanged token role, frame precision, latest-only delivery, write/flush/disconnect and timer/slot cleanup. It also covers polling outage while the snapshot is blocked.
- Go 1.25.8 in an isolated Ubuntu WSL copy: focused `go test -count=1`, `go test -race -count=1` and `go vet` passed for the Realtime handler/use cases, stream hub and Foundation Realtime probe. `go test -race -count=20 -run '^TestStream'` passed for the handler.
- Notification contracts and lifecycle passed (75 Python tests, 206 event checks, 1 archive test); OpenSpec strict change/all passed (21/21 overall). Git whitespace checks passed.

## Broken or unverified

- C02 still needs actual PostgreSQL snapshot isolation and commit/rollback visibility evidence. The resource window and central `realtime` feature-selector registration are outstanding.
- Resource fixtures and the Docker Compose repository targets were skipped. Managed routing/activation and replica measurements remain separately gated.

## Next action

- Stop after C03 local implementation. Keep C02/C03 unchecked and their receipts pending until their prerequisites and required evidence are recorded. C04 remains untouched.

## Notes for the reviewer

- The handler is callable in an isolated HTTP harness. Production routing and listener composition remain integration-owned.
