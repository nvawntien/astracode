Implements: F-03, F-06 (owning digest prerequisite only) | Follows: ADR-0007, ADR-0006, ADR-0011

## Why

Notification PR100 B04/B05 has an approved counts client but no owning Problem/Quiz server or authoritative review queue. Hidden drafts cannot supply review counts, and absent Quiz support cannot be reported as an empty queue.

## What Changes

- Deliver the bounded P0 owning digest source under M1-07 `add-community-submission-lifecycle`, retaining M1-08 `add-quizzes` as the Quiz lifecycle owner. This is not permission for either full roadmap.
- Add durable immutable request binding, snapshot evidence, exact counts and nonrecreatable tombstones, with deterministic clock and recovery behavior.
- Adopt only the three approved counts native/generated files, byte for byte, from immutable handoff `a6f50dc24622d594d88d6e888241de7d50aa265f`. Contract classification: **NON-BREAKING**; no wire redesign or regeneration.
- Add a dormant private server adapter with certificate-derived Notification identity, method authorization, bounded admission, cancellation and a maximum two-second call budget.
- Specify the minimum owning review/Quiz authority prerequisite. Until a reviewed lifecycle provides complete authoritative coverage for both kinds, the actual repository must fail closed. Snapshot persistence and adapter source remain independently deliverable; that partial slice is not a functioning counts dependency.
- Prepare focused unit, SQLmock, actual PostgreSQL and private-server conformance tests. Shared-host resource execution remains prohibited.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `content-moderation`: add restricted immutable aggregate review observations and explicit coverage failure; preserve existing authoring/publication behavior until separate lifecycle authority.

## Impact

Application/domain, owning PostgreSQL repository and dormant gRPC adapter additions in `services/problem`; three approved native/generated files in `proto/problem/v1` and `pkg/pb/problem/v1`; unpromoted migration candidates and evidence in this change folder. Exact paths, gates and test selections are in `design.md` and `authorization-request.md`.

No Notification implementation/ledgers, Inbox worktree, existing listener registration, gateway, schema version, released migration, provisioning, deployment or production configuration changes. P1 producer implementation and historical-detail endpoint remain separately gated. M1-04 entitlement prerequisites and M1-03 DSA containment remain mandatory.

## Approved dormant LCQ follow-up

The actual Orchestrator approved the proposed business choices and dormant D09 slice at LCQ packet b981faf2; exact authority is recorded in design.md. This adds dormant owning lifecycle values, immutable Problem/Quiz revision storage candidates and meaningful test preparation. It does not grant external-owner contract decisions, successful admission/precheck/counts, active schema promotion or P1 producers/history. Work remains within M1-07; no full M1-08 roadmap or unrelated community work.
