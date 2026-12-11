Implements: F-03 | Follows: ADR-0007, ADR-0005, ADR-0011

## Why

Community submission needs application operations connecting existing review transactions and moderation producers. PR114 already owns the persistence and frozen-input foundations; its Notification work is not a dependency for implementing these business operations.

## What Changes

- Reuse selected immutable review values and transaction/publication ports from PR114 without unrelated Notification or Platform changes.
- Implement submission eligibility policy, staff claim, and claimed-review decisions with required atomic moderation publications.
- Consume the exact shared TrackAccess policy from PR125; retain current DSA containment.
- Leave actual external eligibility/precheck adapters, owning schema promotion, approval/publication cutover and public registration with their coordinated owners.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `content-moderation`: add application-level Community eligibility and authorized review orchestration.

## Impact

NON-BREAKING internal application additions in Problem Service. No event/proto/gateway changes, new Outbox, schema DDL, migration renumbering or runtime activation. Issues127/124 coordinate Codex8/4; Codex1 coordinates integration. Existing PR114 source and contributor provenance remain preserved.
