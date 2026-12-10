## 1. Scoped inbox implementation

- [ ] 1.1 A01 Implement one-snapshot page/unread/version queries. Verify: TestInboxSnapshotConsistency races insert/read/list; one shared owner/digest predicate before totals/pagination; empty page and exact decimal version. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [ ] 1.2 A02 Implement three owned REST operations using shared Actor policy. Verify: API-01..05/10/11; malformed/foreign/staff/anonymous cases; no current-role RPC or custom authorization copy. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [ ] 1.3 A03 Implement idempotent read with current snapshot response. Verify: TestReadRetryAfterMutation retains first read_at, no second version bump; returns current coherent version/unread_count after insert/read races. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [ ] 1.4 A04 Build inbox/UI with scope-bound monotonic state. Verify: API-12/14; ignore lower version and previous credential-scope responses; clear state/close stream on logout/role/user switch; no blind count decrements. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [ ] 1.5 A05 Verify owned SQL, authorization and frontend contracts. Verify: make test-notification-unit SLICE=inbox; authorized make test-notification-db SLICE=inbox; concurrent read/insert/retry, safe detail-unavailable and 40+ API example conformance. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [ ] 1.6 A06 Publish evidence/docs and request independent Gate 2. Verify: make test-quick/full, exact-head CI, scenario references and disabled/public integration gate ledger; no staging/archive/activation claim before actual receipts. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).
