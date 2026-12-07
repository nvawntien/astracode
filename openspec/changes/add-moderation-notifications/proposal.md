Implements: F-21 | Addresses: NFR-R04, D05–D09, S01–S03 | Follows: ADR-0005, ADR-0007, ADR-0009, ADR-0011, ADR-0014

## Why

Implement the moderation vertical slice against the reviewed Foundation and permanent contracts.

## What Changes

- Implement author outcome mapping from accepted facts.
- Apply atomic receipts/effects through shared partition infrastructure.
- Implement approved-direction daily scheduler with advisory-lock ownership.
- Generate reviewed count/directory clients before adapter implementation.
- Implement frozen daily evidence and unique restartable fanout.
- Verify moderation/digest privacy and owning SQL races.
- Publish evidence and source-readiness gates.

Owner role: Member 3 — accountable Moderation/Digest owner. All tasks remain unchecked; Gate 1/Apply unapproved.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `notification`: exclusive NC-03, NC-04

## Impact

NON-BREAKING new Notification contracts; existing Auth public behavior, accepted events/ADRs and Submission SSE remain unchanged. See the permanent [program/ownership ledger](../../../docs/architecture/notification/program.md), [contracts](../../../docs/architecture/contracts/notification/README.md) and [onboarding](../../../docs/architecture/notification/onboarding.md). No runtime files or migrations are implemented by this proposal.

## Assigned contributor handoff

B01–B07 assigned to Member 3. Numbered roles are assigned by the Orchestrator; no GitHub identity is invented.
Read the [complete handoff](../../../docs/architecture/notification/handoff/README.md) and
[this child Gate 1 packet](../../../docs/architecture/notification/handoff/gate1-moderation.md).
Use DEV-READY ba3a36e with only the previously approved limited local scope after this child's independent Gate 1/explicit Apply. Assignment does not supply those approvals. All task boxes remain unchecked.
