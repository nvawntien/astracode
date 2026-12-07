Implements: F-21 | Addresses: NFR-R04, D05–D09, S01–S03 | Follows: ADR-0005, ADR-0007, ADR-0009, ADR-0011, ADR-0014

## Why

Implement the inbox vertical slice against the reviewed Foundation and permanent contracts.

## What Changes

- Implement one-snapshot page/unread/version queries.
- Implement three owned REST operations using shared Actor policy.
- Implement idempotent read with current snapshot response.
- Build inbox/UI with scope-bound monotonic state.
- Verify owned SQL, authorization and frontend contracts.
- Publish evidence/docs and request independent Gate 2.

Owner role: Member 2 — accountable Inbox backend owner; Member 4 implements A04 UI. All tasks remain unchecked; Gate 1/Apply unapproved.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `notification`: exclusive NC-02

## Impact

NON-BREAKING new Notification contracts; existing Auth public behavior, accepted events/ADRs and Submission SSE remain unchanged. See the permanent [program/ownership ledger](../../../docs/architecture/notification/program.md), [contracts](../../../docs/architecture/contracts/notification/README.md) and [onboarding](../../../docs/architecture/notification/onboarding.md). No runtime files or migrations are implemented by this proposal.

## Assigned contributor handoff

A01–A06; Member 2 implements A01–A03/A05–A06 and owns all accounting; Member 4 implements A04. Numbered roles are assigned by the Orchestrator; no GitHub identity is invented.
Read the [complete handoff](../../../docs/architecture/notification/handoff/README.md) and
[this child Gate 1 packet](../../../docs/architecture/notification/handoff/gate1-inbox.md).
Use DEV-READY ba3a36e with only the previously approved limited local scope after this child's independent Gate 1/explicit Apply. Assignment does not supply those approvals. All task boxes remain unchecked.
