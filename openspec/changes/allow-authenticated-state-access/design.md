## Context
The S2 backend cannot be initialized:403 AuthorizationFailure despite correct container-scoped Blob Data Contributor. Two independent egress reflectors disagree, including direct TLS checks. No temporary rule was added. Bootstrap currently enforces state+backup default-deny and separate state_operator_ipv4. The actual owner decision permanently changes ONLY astras4state to publicNetworkAccess Enabled/defaultAction Allow, with anonymous/Shared Key disabled.

## Goals / Non-Goals
Remove state source-address maintenance while preserving authenticated private data, native leases and state identity. No other storage account, RBAC, release format, topology or VM changes. This is not S2 runtime acceptance.

## Decisions
- Set state and receipts network default Allow with empty IP lists; backup remains Deny with its existing operator ranges. Keep all account authentication, HTTPS/TLS, retention, locking and prevent_destroy settings.
- Retain the optional state_operator_ipv4 input temporarily as a documented ignored compatibility field; never derive state network rules from it. Backup operator_ipv4 validation remains enforced.
- ADR0016 narrowly supersedes only ADR0004's state-endpoint network restriction; accepted ADR text is immutable. Explicit owner architecture approval does not imply implementation or operational evidence review.
- To resolve the bootstrap chicken-and-egg, make one explicitly authorized management-plane update to the exact existing state account, preserving authentication/security and every other account. Read back before attempting state access; never reset/migrate/copy remote state to bypass an access failure. Reconcile owning Terraform immediately.
- Compare the current state lineage with the preserved accepted snapshot, verify exact target/resource identities and unchanged blob metadata, and exercise a finite lease on ONLY the S2 state blob, releasing it in finally. No lock breaking or other-container writes.
- Generate the separate S2 shutdown0840-only saved plan. Review and guarded apply remain mandatory; the source-network decision does not approve that plan.

## Risks / Trade-offs
The owner accepts broader network reachability and loss of the IP-based defense layer. Entra/RBAC/HTTPS remain mandatory. Never silently restore Deny after this decision; a future reversal needs another owner decision. Backup network rules remain unchanged.

## Verification
Baseline and changed provider-mocked bootstrap tests, negative backup/auth tests, strict OpenSpec and focused release compatibility. Actual account readback/Entra access/lineage/native lease evidence and exact schedule plan are recorded separately. All live S2 acceptance remains open.
