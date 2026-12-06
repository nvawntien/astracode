# Contract-first implementation work packages

Planning only: **0/14 complete**. These are milestone work packages, not a claim this program fits one 1–4 day Apply change. Repartition into the approved single-owner changes and 5–15 session-sized child tasks before any Apply; see [cards/topology](contributors.md). All feature/runtime work requires subsequent authorization.

## 1. Foundation before parallel feature work

- [ ] 1.1 T01 Establish Notification module and owning schema. Verify: (cd services/notification && GOTOOLCHAIN=go1.25.8 go test ./internal/domain/... ./internal/adapter/outbound/persistence/postgres/...). Evidence/cases/ownership: [card T01](contributors.md#t01).

- [ ] 1.2 T02 Freeze native ports, trust and event-consumer foundation. Verify: (cd services/notification && GOTOOLCHAIN=go1.25.8 go test -race ./internal/adapter/inbound/... ./internal/application/port/...). Evidence/cases/ownership: [card T02](contributors.md#t02).

- [ ] 1.3 T03 Publish reviewed F-READY contracts and reusable test harness. Verify: (cd services/notification && GOTOOLCHAIN=go1.25.8 go test -race ./internal/testkit/... ./internal/application/port/...). Evidence/cases/ownership: [card T03](contributors.md#t03).

## 2. Parallel core feature slices

- [ ] 2.1 T04 Deliver own inbox, unread count and monotonic read API. Verify: (cd services/notification && GOTOOLCHAIN=go1.25.8 go test -race ./internal/application/usecase/inbox/... ./internal/adapter/inbound/http/handler/inbox/... ./internal/adapter/outbound/persistence/postgres/...). Evidence/cases/ownership: [card T04](contributors.md#t04).

- [ ] 2.2 T05 Deliver author moderation and failed pre-check effects. Verify: (cd services/notification && GOTOOLCHAIN=go1.25.8 go test -race ./internal/application/usecase/moderation/... ./internal/adapter/inbound/kafka/...). Evidence/cases/ownership: [card T05](contributors.md#t05).

- [ ] 2.3 T06 Deliver daily authoritative moderator digest. Verify: (cd services/notification && GOTOOLCHAIN=go1.25.8 go test -race ./internal/application/usecase/digest/... ./internal/adapter/outbound/problem/... ./internal/adapter/outbound/auth/...). Evidence/cases/ownership: [card T06](contributors.md#t06).

- [ ] 2.4 T07 Deliver owner-scoped realtime invalidation. Verify: (cd services/notification && GOTOOLCHAIN=go1.25.8 go test -race ./internal/application/usecase/realtime/... ./internal/adapter/outbound/stream/... ./internal/adapter/inbound/http/handler/realtime/...). Evidence/cases/ownership: [card T07](contributors.md#t07).

## 3. Transport and reminder delivery

- [ ] 3.1 T08 Extract generic SMTP transport with Auth regression evidence. Verify: (cd pkg && GOTOOLCHAIN=go1.25.8 go test -race ./mailtransport/...); (cd services/auth && GOTOOLCHAIN=go1.25.8 go test -race ./internal/adapter/outbound/mail/... ./internal/application/usecase/auth/...). Evidence/cases/ownership: [card T08](contributors.md#t08).

- [ ] 3.2 T09 Deliver durable email state and fenced execution controller. Verify: (cd services/notification && GOTOOLCHAIN=go1.25.8 go test -race ./internal/application/usecase/delivery/... ./internal/adapter/outbound/mail/... ./internal/adapter/outbound/persistence/postgres/...). Evidence/cases/ownership: [card T09](contributors.md#t09).

- [ ] 3.3 T10 Deliver Contest authorization client and independent reminder channels. Verify: (cd services/notification && GOTOOLCHAIN=go1.25.8 go test -race ./internal/application/usecase/reminder/... ./internal/adapter/outbound/contest/... ./internal/adapter/inbound/kafka/...). Evidence/cases/ownership: [card T10](contributors.md#t10).

## 4. Frontend integration and acceptance

- [ ] 4.1 T11 Deliver frontend inbox, unread badge and authorized detail navigation. Verify: (cd website && npm run typecheck && npm test -- notifications). Evidence/cases/ownership: [card T11](contributors.md#t11).

- [ ] 4.2 T12 Integrate reviewed private servers, gateway, configuration and shared wiring. Verify: GOTOOLCHAIN=go1.25.8 make test-quick; GOTOOLCHAIN=go1.25.8 make test; run reviewed protobuf/router/config checks. Evidence/cases/ownership: [card T12](contributors.md#t12).

- [ ] 4.3 T13 Verify owned-stack recovery and publish external acceptance gates. Verify: Reviewed isolated fixture command after resource approval; GOTOOLCHAIN=go1.25.8 make test; npm --prefix docs/architecture/contracts/events/checks test. Evidence/cases/ownership: [card T13](contributors.md#t13).

- [ ] 4.4 T14 Publish contracts, runbooks and Gate 2 readiness ledger. Verify: openspec validate --all --strict --no-interactive; GOTOOLCHAIN=go1.25.8 make test; git diff --check. Evidence/cases/ownership: [card T14](contributors.md#t14).
