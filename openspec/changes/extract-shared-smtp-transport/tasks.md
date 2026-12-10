## 1. Scoped smtp implementation

- [ ] 1.1 S01 Extract generic protocol port/mechanics without Notification policy. Verify: Auth verification/reset adapter API/templates/links/policies retained; Notification remains separate; no new service. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [ ] 1.2 S02 Bound dial/TLS/I/O/cancellation/cleanup. Verify: Certificate verification, minimum caller/socket deadlines, cancel-close and joined cleanup; no global Auth-policy change. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [ ] 1.3 S03 Classify positive DATA and QUIT/uncertainty separately. Verify: Accepted DATA survives QUIT failure for Notification classification; dropped final reply indeterminate; no raw sensitive errors. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [ ] 1.4 S04 Prove Auth adapter regression compatibility. Verify: Existing verification/reset suites plus controlled transcripts pass; any observable Auth policy change needs separate approved scope. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [ ] 1.5 S05 Publish refactor evidence and normal lifecycle gates. Verify: pkg/Auth tests/race/vet/full/CI and owner review; controlled staging Auth mail verification before archive; no managed email/resources authorized now. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).
