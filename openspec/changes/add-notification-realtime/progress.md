# progress.md ? add-notification-realtime

## Verified state
- Branch `feature/add-notification-realtime`; Issue #98 and draft PR #101 authorize bounded C01?C04 Apply. DEV-READY `ba3a36e` and implementation ancestor `b058120` are intact. F-READY remains unpublished.
- C01 remains complete with implementation `0377656` and evidence `509ed21`. The baseline C01 unit/race probe and lifecycle check passed again before C02.
- C02 local implementation and deterministic tests are verified with Go 1.25.8 on an isolated Ubuntu WSL copy. C02 remains unchecked and its receipt stays pending.

## Last session
- Added owning `RevisionReader`, actor-scoped snapshot usecase and a bounded owner-version polling hub. Snapshots use one read-only REPEATABLE READ transaction and the shared owner/digest policy; only version is shared by a polling group.
- `TestRevision*` covers transaction options, bound visibility, missing-owner 0/0, max int64, error cleanup and bounded read slots. These tests use database doubles.
- `TestSnapshot*` covers exact decimal JSON, separate Moderator/User counts for the same owner and fresh session authorization across reads. `TestPolling*` covers modeled committed changes and rollback, owner/session isolation, connection/worker/batch limits, coalescing, cancellation, DB outage and shutdown.
- Focused `go test -count=1`, `go test -race -count=1` and `go vet` passed for both Realtime usecases, the HTTP handler, stream hub, PostgreSQL reader and Foundation Realtime probe. PostgreSQL execution was limited to `^TestRevision` unit tests. Notification contracts (75 Python tests, 206 event tests and archive probe), OpenSpec strict change/all (21/21), and `git diff --check` passed.

## Broken or unverified
- C02 requires actual owning PostgreSQL isolation evidence for coherent version/unread count and commit/rollback visibility. The resource window and central `realtime` feature-selector registration are outstanding. No SQL or replica fixture was run.
- Full and quick repository targets invoke Docker Compose and were skipped. Foundation lifecycle, integration, managed activation and p95 verification remain separately gated.

## Next action
- Stop after the authorized C02 work. Keep the checkbox and child receipt pending until authorized real SQL verification is recorded. C03 remains untouched.

## Notes for reviewer
- Hub defaults are 2s, 100 connections per replica, 3 per owner, 4 workers and 100 owners per batch. The shared PostgreSQL reader also bounds initial snapshots and polls to four read slots.
