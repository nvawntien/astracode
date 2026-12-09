Implements: F-09 | Follows: ADR-0005, ADR-0007, ADR-0011, ADR-0014

## Why

Notification needs durable Contest-owned evidence that a reminder is eligible and that an attempt can proceed. The first M2-01 slice establishes that authority from the same schedule and registration records Contest will use for its lifecycle.

## What Changes

- Establish Contest identity, immutable confirmed schedule revisions, and durable registration identity and eligibility. Schedule confirmation depends on authoritative Problem reservation evidence.
- Implement the three transport-independent ADR0014 operations and durable decision, grant and outcome recovery.
- Plan the Contest-owned scheduler and producer for normal and catch-up reminders using the permanent event contract and shared relay.
- Leave contest submission admission, Problem integration and reservation rollout, judging projections, standings, ranking, live leaderboard, rating, learning and UI for later approved scope. This slice cannot satisfy the entire M2-01 lifecycle.

## Capabilities

### New Capabilities

- `contest` covers authoritative schedule and registration state, reminder obligations and attempt authority.

### Modified Capabilities

None. The existing Notification consumer requirements still apply.

## Impact

Contest owns the new source and candidate persistence in its own boundary. Notification consumes the existing event and later the approved private native protocol. The canonical M1-03 and M1-10 dependencies remain in force for full M2-01. A bounded early Apply exception is requested separately from Gate 1 and confers source preparation authority only.
