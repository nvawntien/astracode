## 1. Scoped smtp implementation

- [x] 1.1 S01 Extract generic protocol port/mechanics without Notification policy. Verify: Auth verification/reset adapter API/templates/links/policies retained; Notification remains separate; no new service. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [x] 1.2 S02 Bound dial/TLS/I/O/cancellation/cleanup. Verify: Certificate verification, minimum caller/socket deadlines, cancel-close and joined cleanup; no global Auth-policy change. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [x] 1.3 S03 Classify positive DATA and QUIT/uncertainty separately. Verify: Accepted DATA survives QUIT failure for Notification classification; dropped final reply indeterminate; no raw sensitive errors. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [x] 1.4 S04 Prove Auth adapter regression compatibility. Verify: Existing verification/reset suites plus controlled transcripts pass; any observable Auth policy change needs separate approved scope. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [ ] 1.5 S05 Publish refactor evidence and normal lifecycle gates. Verify: pkg/Auth tests/race/vet/full/CI and owner review; controlled staging Auth mail verification before archive; no managed email/resources authorized now. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

## Task acceptance evidence

- S01: pkg/mailtransport handles one caller-configured attempt; Auth adapter retains MailProvider, templates, token links, config/admission and public behavior. No Notification policy, shared workers or persistence. Verify both Auth-facing methods with synthetic messages and no unrelated module changes.
- S02: test certificate/hostname and TLS/STARTTLS failures; deadlines for dial/handshake/read/write using the earlier context/config bound; cancellation closes and joins cleanup. Verify no unbounded goroutines or leaked connections. Preserve release validation and Auth behavior.
- S03: controlled SMTP transcripts: final DATA positive plus QUIT failure, definitive 4xx and 5xx non-acceptance, dropped final DATA reply and interrupted started send. Verify accepted/transient/permanent/indeterminate classifications, independent cleanup result, Auth's existing QUIT error, no automatic retries or sensitive telemetry.
- S04: execute existing Auth verification, registration/resend/forgot/reset, abuse/admission and SMTP/config regression tests; compare rendered templates, fragment/query token links and public/error outcomes; add synthetic TLS/deadline/cancellation transcripts. Never use real recipients.
- S05: record exact tested source, commands/results/skips, shared package/Auth race/vet, Go1.25.8 quick/full and exact-head hosted CI; obtain independent technical and Auth-owner review, then normal Gate2, explicitly authorized controlled staging Auth verification/reset and official archive. No staging/deployment/activation is authorized by this proposal.

Checkboxes are updated only with actual task acceptance in the existing child record. The earlier host release covered the recorded
9f7949bc verification only. The renewed M0-14 shared-host hold has no current release record; no new local
protocol tests, builds or fixtures run during this hold. Ordinary hosted CI remains available. Controlled
staging and archive remain uncompleted and require their own authorization.
