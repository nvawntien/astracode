Implements: F-21 | Addresses: NFR-R04, D05–D09, S01–S03 | Follows: ADR-0005, ADR-0007, ADR-0009, ADR-0011, ADR-0014

## Why

Implement the reminder vertical slice against the reviewed Foundation and permanent contracts.

## What Changes

- Freeze and generate reviewed Contest native response/state contract first.
- Implement same-attempt authorize/resolve/report recovery.
- Implement logical aliases and independent channel coordinator.
- Implement local in-app transaction recovery/deadline barrier.
- Verify typed outcomes and durable native recovery.
- Publish client-ready and M2-01 joint acceptance handoff.

Owner role: Central authorization owner. No named assignment. All tasks remain unchecked; Gate 1/Apply unapproved.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `notification`: exclusive NC-08

## Impact

NON-BREAKING new Notification contracts; existing Auth public behavior, accepted events/ADRs and Submission SSE remain unchanged. See the permanent [program/ownership ledger](../../../docs/architecture/notification/program.md), [contracts](../../../docs/architecture/contracts/notification/README.md) and [onboarding](../../../docs/architecture/notification/onboarding.md). No runtime files or migrations are implemented by this proposal.
