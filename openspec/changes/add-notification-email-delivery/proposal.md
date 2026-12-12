Implements: F-21 | Addresses: NFR-R04, D05–D09, S01–S03 | Follows: ADR-0005, ADR-0007, ADR-0009, ADR-0011, ADR-0014

## Why

Implement the email vertical slice against the reviewed Foundation and permanent contracts.

## What Changes

- Freeze and generate approved eligible-email native client first.
- Implement durable claims/outcomes and independent channel history.
- Implement bounded single-launch SMTP controller.
- Implement only proven-safe retry and recipient refresh.
- Verify physical fencing/privacy/isolation under approved fixtures.
- Publish disabled-mode acceptance and readiness ledger.

Owner role: Central delivery owner. No named assignment. All tasks remain unchecked; Gate 1/Apply unapproved.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `notification`: exclusive NC-05, NC-07

## Impact

NON-BREAKING new Notification contracts; existing Auth public behavior, accepted events/ADRs and Submission SSE remain unchanged. See the permanent [program/ownership ledger](../../../docs/architecture/notification/program.md), [contracts](../../../docs/architecture/contracts/notification/README.md) and [onboarding](../../../docs/architecture/notification/onboarding.md). No runtime files or migrations are implemented by this proposal.
