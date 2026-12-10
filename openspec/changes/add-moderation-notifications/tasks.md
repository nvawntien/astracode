## 1. Scoped moderation implementation

- [ ] 1.1 B01 Implement author outcome mapping from accepted facts. Verify: Problem/Quiz approval/changes/rejection/failed-precheck only; safe controlled references; passed/system_error has no failure notice. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [ ] 1.2 B02 Apply atomic receipts/effects through shared partition infrastructure. Verify: Concurrent duplicate/version replay/commit-offset gap; known-field conflict quarantine; no direct MarkMessage on a later unresolved partition record. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [ ] 1.3 B03 Implement approved-direction daily scheduler with advisory-lock ownership. Verify: TestDigestAdvisoryLock requires dedicated session while running; loss cancels/fences writes; 09:00 due, [09:00,09:15), Pending+claimed-undecided, zero closes daily batch. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [ ] 1.4 B04 Generate reviewed count/directory clients before adapter implementation. Verify: Blocked only for wire adapters until ADR0015/native owners approve exact contracts; pinned generation/diff check plus deterministic lost/expired/incomplete snapshot doubles; do not invent wire or wait for real servers to write B01/B02. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [ ] 1.5 B05 Implement frozen daily evidence and unique restartable fanout. Verify: No partial directory complete; immutable successful snapshots; daily recipient uniqueness; concurrent controller/restart/cutoff and uncertain commit recovery; no historical batch catch-up. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [ ] 1.6 B06 Verify moderation/digest privacy and owning SQL races. Verify: make test-notification-unit SLICE=moderation; separately approved make test-notification-db SLICE=moderation; source outages differ from zero, no raw details/PII, owner-role/snapshot/cutoff cases. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [ ] 1.7 B07 Publish evidence and source-readiness gates. Verify: CI and scenario coverage pass; real Problem counts/details/quiz producer/Auth directory remain explicit activation gates, not fabricated from doubles; normal lifecycle receipts required. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).
