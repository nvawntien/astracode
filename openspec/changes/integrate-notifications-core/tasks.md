## 1. Scoped integration implementation

- [ ] 1.1 I01 Assemble reviewed features without deferring Foundation tooling. Verify: Module CI/migration/harness and necessary generated clients already exist in Foundation/approved child tasks; only assembly/shared compatibility reconciliation here. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [ ] 1.2 I02 Implement reviewed Auth private servers under Auth ownership review. Verify: Separate secure method-scoped listener, original public RPC unchanged, complete snapshot/eligibility/privacy/isolated-capacity tests; generated schema already approved. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [ ] 1.3 I03 Register public routes and shared frontend shell centrally. Verify: Trusted exp provenance/route parity; unified Actor for all surfaces, no direct-header bypass; private methods never gateway exposed. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [ ] 1.4 I04 Run owned-stack and replica/session integration acceptance. Verify: SQL/Kafka/SMTP/Auth/Frontend concurrency/recovery cases; no source server readiness inferred; managed single-replica ADR constraint retained. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [ ] 1.5 I05 Coordinate joint remote and managed-readiness evidence. Verify: M1-07/08, M1-13, M2-01 and platform evidence scoped by capability; unproven channels remain off, no circular demand for full M2-01 before client work. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [ ] 1.6 I06 Publish runbooks/contracts and per-child evidence mapping. Verify: Retain accepted event/ADR bytes, classify owner gates, validate links/strict specs, map every scenario to evidence; no canonical plan edit. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

- [ ] 1.7 I07 Prepare Gate 2 and actual lifecycle receipts. Verify: Independent cross-tool/human review, exact-head CI, approved staging/session, official archive separately authorized and postmerge CI; no general staging exemption or self-approval. Owned files and parent cards: [permanent ledger](../../../docs/architecture/notification/program.md#task-accounting).

## Evidence and execution boundary

Task IDs/checkboxes above are unchanged. Each task uses the existing central owner, file scope and
prerequisite/test table in design.md and permanent ledger. Complete a task only after its real tests and
source evidence pass, using the existing namespaced record-task helper and one checkbox/receipt changeset.
Do not edit another child's record. No implementation task is completed during Propose.

Current proposal verification: `openspec validate integrate-notifications-core --strict --no-interactive`, permanent
`validate-contracts.py` and `validate-lifecycle.py`, documentation links/anchors and `git diff --check`.
Go/runtime/SQL/SMTP/browser and remote acceptance commands in design are future Apply obligations;
source must exist, actual selectors must be registered and resource authority must apply before execution.
