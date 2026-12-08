# progress.md — add-moderation-notifications

## Verified state

- B01 remains the only completed task (1/7). Its tested source is `436c7336c513a33432c47fa333359365f10f5700` and receipt is `44fd2d2`. Gate 1, DEV-READY base `ba3a36e`, and implementation base `b058120` remain recorded.
- Previous B02/B03/B05 checkpoints and their test evidence remain in `1ce1488`, `1e54838`, and `cfb49b1`. The PR100 Linux baseline at `cfb49b1` passed hosted Go, contract, and CI checks. Local Notification module baseline passed.
- Scoped r2 handoff `dde1175` adopts the approved artifacts from `a6f50dc2`. Auth/Problem proto pins, generated hashes and ADR0015 accepted copy match. protoc 36.1, Go plugin 1.36.11 and gRPC plugin 1.6.2 regenerated all four files byte-identically using Windows-compatible paths.
- Implementation source `43814f879d59b5047f272b8719284c07f61a3f13` passed Go 1.25.8 Notification `go test -count=1 ./...`, `go test -race -count=1 ./...`, and `go vet ./...`. Focused Auth/Problem/digest race tests passed 20 runs. Moderation Foundation unit slice passed under race.
- Generated `pkg/pb` race tests and vet passed. Strict OpenSpec passed 21/21. Contract/lifecycle validators, frozen interface check and `git diff --check` passed.
- Repository quick/full scripts hit the existing Windows launch-guard compile and open logger-file cleanup failures. Events passed 205/206 on Windows; the archive fixture could not create its symlink.

## Last session

- B04 tested the generated RPC method paths with local mutual TLS, exact counts and observations, complete empty population, incomplete/mixed/duplicate/looped/capacity cases, wrong identity, unavailable sources, and stable lost-reply request/page bindings.
- B03/B05 doubles verify durable prepare/reserve before I/O, no call on uncertainty, 2s/call, 3 calls/5s, 9 across restart per operation, lock loss and cutoff. `TestDigestFanoutRetainsAdmittedCommitObservedAfterCutoff` keeps the effect and prevents a replacement.
- [PR100 authorizes B04 local Apply](https://github.com/nvawntien/astracode/pull/100#issuecomment-7512523534). Central candidate SQL at `ac49e47d` passed four groups and five helper subgroups as recorded in the [handoff](https://github.com/nvawntien/astracode/pull/100#issuecomment-7512203385).

## Broken or unverified

- B03/B05 require central persistence promotion, focused wiring authorization, and member SQL proof. The agreed bridge uses live-session vs primary recovery, stable IDs, and central generation/uniqueness/version ownership. The feature writer inserts only the typed inbox row. A successful commit has TargetID/Exists; primary recovery supplies ObservedAt.
- Candidate `FreezeEvidence` and `LoadEvidence` need a timestamp precision decision. PostgreSQL `observed_at timestamptz` drops sub-microsecond native values, so an exact replay can conflict. The local clients and doubles preserve nanoseconds.
- B02 durable incident/recovery wiring awaits persistence promotion. The [event owner approved the held-partition policy](https://github.com/nvawntien/astracode/pull/104#issuecomment-7512524123). Existing local behavior holds unresolved offsets.
- B04 acceptance needs owning Auth/Problem/Quiz conformance and remote identity/ACL/capacity evidence. The local adapters and tests do not require deployed servers.
- B06 needs registered feature selectors, an explicit resource window and actual SQL/Kafka evidence. `TestFoundationInvariantBindings`, `TestFoundationEffectOrigins`, `TestFoundationSchemaInvariants`, and `TestFoundationVersionMismatch` skipped under the fixture gate.
- B07 needs B01–B06 evidence, producer/source readiness, exact-head CI and independent review. F-READY remains unpublished.

## Notes for reviewer

- Active schema2 and disabled runtime composition were preserved. Changes adopt the client handoff only and keep the PR100 Foundation disclosure.
