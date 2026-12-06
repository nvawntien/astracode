Implements: F-02 | Addresses: NFR-D05, NFR-S03 | Follows: ADR-0005, ADR-0011

## Why

M1-03 needs a durable distinction between DSA and Beyond LeetCode before M1-04 adds entitlement. Today's catalog has neither a track attribute nor a track-aware authorization boundary, so adding premium content without an explicit transition would expose it through existing reads.

## What Changes

- Require exactly `dsa` or `beyond-leetcode` on persisted coding problems; migrate existing problems to `dsa` without changing their identities, visibility, statements, tags or testcases.
- Add an optional exact track filter to public, own and staff catalogs, intersected with current search, difficulty, tag and visibility rules before counting/pagination. Return track on allowed problem representations and internal submission metadata.
- Propose **P1**: omitted creation input means `dsa`; omitted list filter means all tracks eligible for that caller. Empty, null, malformed, unknown and unsupported tracks fail closed rather than becoming DSA.
- Propose **P2**: track is immutable after creation, including for staff; explicitly supplied updates may only repeat the stored track.
- Propose **P3**: before M1-04, Beyond LeetCode exists only as staff-authored Hidden drafts for staff authoring/inspection. Deny its publication and ordinary-user access across reads, mutations, testcase administration and internal submission metadata; deny public content even if mistakenly Published. No teasers yet. These are Gate 1 proposals, **not approved requirements**.
- Version Redis metadata and reject missing/invalid tracks; reapply authorization on every request. Preserve the existing judging, outbox and AttemptID contracts.
- REST additions and gRPC response field: **NON-BREAKING** under ADR-0005. Explicitly supplied unknown `track` values, previously ignored, now fail validation; this intended tightening is recorded in the contract draft. If review classifies it as BREAKING, require coordinated website/release handling under ADR-0005 before apply.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `problem-catalog`: track classification, filtering, representations and safe transitional visibility; track-aware authoring constraints expressed here to avoid reopening the wider moderation lifecycle.

- `content-moderation`: narrowly qualify existing authoring, publication, console and testcase permissions for the proposed transitional track policy; no new moderation lifecycle.

## Impact

Problem domain/application, PostgreSQL migration and owning expected schema version, HTTP DTOs/repositories/mappers, submission metadata gRPC/cache and website catalog/authoring types and controls. Interface drafts live in `contracts/` inside this change. No gateway route additions or identity-header changes. See design for the content-moderation boundary and downstream handoffs.

Dependencies verified on `origin/develop` at `2c557509c460717bf43b08d9a63942b4fd3c906b`: M0-04, M1-01 pilot and M1-02 are archived. Accepted ADR-0005 and ADR-0011 govern this proposal; ADR-0007/PR #86 and M0-14/PR #84 remain proposals/in-flight work. M1-06's remote contract draft is coordination evidence, not an approved dependency or permission to emit events.

Out of scope: Premium membership/entitlement, gateway entitlement propagation, System Design, quizzes, notification producers/consumers, relay changes, contest reservations, leaderboard/XP, pilot content seeding, production configuration and deployment. No canonical spec or product-document edits in this planning PR.

Gate 1 must resolve P1–P3 and the rollout fence before implementation. This proposal stops at independent technical review; neither apply nor merge is authorized.
