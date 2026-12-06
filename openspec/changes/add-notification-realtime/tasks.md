## 1. Scoped realtime implementation

- [ ] 1.1 C01 Issue/verify Notification tickets through shared session policy. Verify: Original session_iat/session_exp and role; exp=min(now+60,session_exp), wrong purpose/owner/cutoff/unavailable negatives; never renew authority. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [ ] 1.2 C02 Implement coherent snapshot and durable version polling. Verify: Same predicate as REST; snapshot unread/version; committed changes only; bounded one poll per active owner per replica. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [ ] 1.3 C03 Implement bounded SSE output and cleanup. Verify: Fresh session/expiry/revocation checks before private output and heartbeat; session-expiry close, 5min cap, Origin/slot/slow-client/write-failure cleanup. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [ ] 1.4 C04 Build deterministic reconnect and two-replica fixtures. Verify: Snapshot repairs missed state, Last-Event-ID not replay, old-scope responses ignored; local two-replica test does not enable managed replicas contrary to ADR0007 §5.5. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [ ] 1.5 C05 Verify authorization transition/concurrency acceptance. Verify: make test-notification-unit SLICE=realtime; authorized make test-notification-db SLICE=realtime; role/session/cutoff/pause/owner mismatch and coalescing/race cases. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [ ] 1.6 C06 Publish visibility/resource evidence and Gate 2 packet. Verify: Measured authorized replica p95/cleanup evidence and exact-head CI; no rewrite of Submission SSE, no managed multi-replica or route activation without owners. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).
