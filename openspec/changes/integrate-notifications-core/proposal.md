Implements: F-21 | Addresses: NFR-R04, D05–D09, S01–S03 | Follows: ADR-0005, ADR-0007, ADR-0009, ADR-0011, ADR-0014

## Why

Implement the integration vertical slice against the reviewed Foundation and permanent contracts.

## What Changes

- Assemble reviewed features without deferring Foundation tooling.
- Implement reviewed Auth private servers under Auth ownership review.
- Register public routes and shared frontend shell centrally.
- Run owned-stack and replica/session integration acceptance.
- Coordinate joint remote and managed-readiness evidence.
- Publish runbooks/contracts and per-child evidence mapping.
- Prepare Gate 2 and actual lifecycle receipts.

Owner role: Central integration owner. No named assignment. All tasks remain unchecked; full Integration Gate 1/Apply unapproved. The Orchestrator separately authorized only the early I03 shared Auth credential source and its regression tests; see design/progress and ledger evidence.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `notification`: exclusive NC-01, NC-06, NC-09

## Impact

NON-BREAKING new Notification contracts; existing Auth public behavior, accepted events/ADRs and Submission SSE remain unchanged. See the permanent [program/ownership ledger](../../../docs/architecture/notification/program.md), [contracts](../../../docs/architecture/contracts/notification/README.md) and [onboarding](../../../docs/architecture/notification/onboarding.md). No runtime files or migrations are implemented by this proposal.
