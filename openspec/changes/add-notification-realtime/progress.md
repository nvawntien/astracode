# progress.md — add-notification-realtime

## Verified state

- Branch `feature/add-notification-realtime` in `D:/Cloud/astracode-realtime`. Issue #98 and draft PR #101 record bounded C01–C04 Apply on DEV-READY `ba3a36e`, ancestor `b058120`. F-READY remains unpublished.
- C01 is complete (`0377656`, evidence `509ed21`). C02 (`fb82c8a`) implements coherent snapshot and bounded polling. C03 (`e363af2`, admission timeout `9696315`) implements SSE and depends on C02 acceptance. C04 has deterministic fixtures (`6cc65eb`) and the opt-in source below. C02–C06 remain unchecked with pending receipts.

## C04 source preparation

- Source: `services/notification/internal/adapter/inbound/http/handler/realtime/replica_live_fixture_test.go` (`runC04OwningReplicaFixture`, `c04FixtureResources`, `c04FixtureMarkRead`) and sibling `replica_live_transport_test.go` (`startC04HTTP`, `readC04Frame`). The helper accepts a bounded context, authorization reference, exact source SHA, two dedicated loopback listeners/pools, and centrally seeded synthetic recipient/item IDs. It validates owning schema/role and the disposable DB marker before serving or writing.
- Source assertions cover a read/version commit on A observed via B polling, rollback with a distinct next committed watermark, missed-wakeup reconnect with old/future/missing Last-Event-ID, scoped User/Moderator snapshots, canceled-scope output, foreign-owner isolation, stable inbox/effect counts and resource cleanup. Pool/listener ownership transfers after validating inputs. Central can check final cleanup after its wrapper subtest returns.
- Central needs to enroll the owning PostgreSQL fixture, supply the seed and independent pools/listeners, and register an actual test wrapper calling `runC04OwningReplicaFixture` in the Realtime HTTP package. The helper has no default live test entry or resource allocator. C04 source preparation does not authorize execution.

## Verification

- Go 1.25.8 on isolated Ubuntu WSL. `go test -c` compiled the Realtime HTTP test package. `TestC04FixtureFrameReader`, `TestC04FixtureLoopbackListenerValidation`, `TestC04FixtureClosesEnrolledListenerOnTestExit` and `TestC04FixtureRequiresEnrollment` passed without opening sockets or connecting to a DB. Handler/hub unit and race tests and go vet passed. `go test -race -count=20 -run '^TestC04Fixture'` passed. No focused case skipped.
- Notification contract and lifecycle checks passed (75 Python, 206 event checks, 1 archive test); OpenSpec strict and Git diff checks passed. Actual PostgreSQL, two-instance and performance runs were not executed.

## Pending acceptance and handoff

- C02 source remains `postgres/revision.go` (`(*RevisionReader).Snapshot`, `(*RevisionReader).Versions`). `revision_test.go` uses DB doubles. C02 still needs real snapshot isolation, commit/rollback, missing owner and visibility parity. `SLICE=realtime` currently selects Foundation SQL only. Central owns registration of actual names and requires non-skipped feature PASS.
- Reassess C03 after C02. C04 remains pending actual two-instance results and verified cleanup. C05 owns the separate authorization/concurrency and live revision SQL tests after F-READY and the applicable approvals. C06 needs accepted prerequisites, authorized p95 measurement and Gate 2 evidence.
