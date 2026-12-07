Implements: F-21 | Addresses: NFR-R04, D05–D09, S01–S03 | Follows: ADR-0005, ADR-0007, ADR-0009, ADR-0011, ADR-0014

## Why

Implement the realtime vertical slice against the reviewed Foundation and permanent contracts.

## What Changes

- Issue/verify Notification tickets through shared session policy.
- Implement coherent snapshot and durable version polling.
- Implement bounded SSE output and cleanup.
- Build deterministic reconnect and two-replica fixtures.
- Verify authorization transition/concurrency acceptance.
- Publish visibility/resource evidence and Gate 2 packet.

Owner role: Member 1 — accountable Realtime owner. All tasks remain unchecked; Gate 1/Apply unapproved.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `realtime-updates`: exclusive NTF-RT01, NTF-RT02, NTF-RT03

## Impact

NON-BREAKING new Notification contracts; existing Auth public behavior, accepted events/ADRs and Submission SSE remain unchanged. See the permanent [program/ownership ledger](../../../docs/architecture/notification/program.md), [contracts](../../../docs/architecture/contracts/notification/README.md) and [onboarding](../../../docs/architecture/notification/onboarding.md). No runtime files or migrations are implemented by this proposal.

## Assigned contributor handoff

C01–C06 assigned to Member 1. Numbered roles are assigned by the Orchestrator; no GitHub identity is invented.
Read the [complete handoff](../../../docs/architecture/notification/handoff/README.md) and
[this child Gate 1 packet](../../../docs/architecture/notification/handoff/gate1-realtime.md).
Use DEV-READY ba3a36e with only the previously approved limited local scope after this child's independent Gate 1/explicit Apply. Assignment does not supply those approvals. All task boxes remain unchecked.
