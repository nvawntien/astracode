Implements: F-21 | Addresses: NFR-R04, P05, C04, A04, S01–S03, S08–S09, S12–S13, D05–D09, O01–O02 | Follows: ADR-0005, ADR-0007, ADR-0009, ADR-0011, ADR-0014

## Why

The accepted event contracts and email/reminder architecture have no Notification runtime consumer, inbox or delivery state. M1-10 needs stable contracts and a shared foundation so contributors can implement separate features without competing over identity, persistence, migrations, wiring or recovery policy.

## What Changes

- Propose a Notification-owned service/database, inbox and unread/read state, author moderation/pre-check outcomes, daily moderator count digest, and private realtime invalidation with durable recovery.
- Draft NON-BREAKING REST/private RPC additions using existing OpenAPI/protobuf conventions. Reuse all 14 accepted event schemas and six cohorts without modifying them. Three event types drive Notification effects.
- Plan shared generic SMTP extraction with separate Auth/Notification policy and credentials, current eligible Auth lookup, durable channel effects, and the Accepted ADR-0014 Contest client. No email microservice.
- Prepare 14 **unchecked work packages**, foundation readiness, five parallel member streams, task cards, owned files, test commands and cross-owner gates.
- **Recommend seven coordinated single-owner functional changes**, foundation first, with a separate Auth/shared SMTP refactor prerequisite under the workflow’s refactor rule, rather than silently treating this whole milestone as a 1–4 day change. This program-level proposal is NOT permission to Apply all work on one branch. Orchestrator must approve decomposition and repartition the deltas/tasks before Apply. A single integration branch is an explicit alternative requiring a size/topology exception; none is assumed. See [contributor plan](contributors.md#git-and-task-accounting).

In scope: the delivery-plan M1-10 row and F-21 Must problem/quiz outcomes, failed pre-check notice (FRD UC-01), moderator digest, contest-reminder consumer/channel clients, inbox and realtime. Product timing is 09:00 Asia/Ho_Chi_Minh for digest and 30 minutes before contest start with approved D02 catch-up. Moderation details remain Problem-owned and fetched by the authenticated frontend.

Out of scope: social/post/follow notifications, premium expiry, mute preferences (Should), Analytics, Contest producer/server/runtime, rating, new tracks, owner database reads, provider selection, deployment and managed-email activation. Managed email remains disabled until all Accepted ADR readiness gates pass. All implementation tasks stay unchecked during Propose.

## Capabilities

### New Capabilities

None: reuse existing capability names.

### Modified Capabilities

- `notification`: add runtime inbox, moderation/digest, recipient resolution, durable channel/SMTP behavior and readiness obligations alongside the 13 accepted contract requirements.
- `realtime-updates`: add Notification-specific authenticated invalidation/snapshot delivery and multi-replica recovery; preserve every existing Submission SSE requirement unchanged.

## Impact

Future modules: `services/notification`, generic `pkg/mailtransport`, reviewed Auth private methods/adapter changes; Notification-side Problem digest and Contest authorization clients. Central integration owns protobuf generation, configuration, Goose registration, gateway/routes and website shell. No such runtime file is created in this proposal.

Read [design](design.md), [contracts](contracts/README.md), [persistence/interfaces](persistence.md), [task cards and DAG](contributors.md), [verification/dependencies](verification.md), and [decision log](decisions.md). Draft contracts live only in this change until review; canonical specs, accepted ADRs, event contracts, runtime and delivery plan remain unchanged.

Cross-owner contract reviews, digest operational policy, decomposition and measured physical/commit-deadline feasibility remain explicit gates. Fixture-based development does not require M2-01 runtime completion; real cross-service and managed acceptance remain under their actual owners, never inferred from mocks.
