Implements: F-15 | Follows: ADR-0007

## Why
Learners need a deterministic next step through readings and mixed problem/quiz practice. Issue [#135](https://github.com/nvawntien/astracode/issues/135) tracks the authorized full Learning feature; this delegated worktree delivers its independent initial business slice while runtime dependencies remain separate.

## What Changes
- Supply original unpublished DSA foundations and Beyond LeetCode OS basics reading templates for M2-05/M2-11, with worked examples/self-checks and no invented live practice references; M1-12 practice content remains a separate dependency.
- Add one-level roadmap DAG validation, staff authoring, reading completion, trusted solved-item projection, per-user progress, follow and Continue Learning use cases.
- Apply existing shared TrackAccess on every content read and learner mutation; expose premium structure through an explicit safe teaser projection.
- Add an isolated Go module and deterministic tests with transactional repository ports.
- NON-BREAKING: internal Go interfaces only; no public API, gateway, protobuf or event contract changes.

## Capabilities
### New Capabilities
- `learning-roadmap`: flat DAG roadmaps, mixed practice completion, safe access and next-node recommendations.
### Modified Capabilities
None. No canonical learning-roadmap specification exists on the base.

## Impact
Writes only new `services/learning/**` and this change folder. ADR-0007 assigns future storage to `learning_db`. No shared workspace, Auth, Problem, Quiz, runtime, migration, tooling or frontend changes. Persistence, events/backfill, listeners, routes and UI remain unchecked follow-up work; this slice is not a running service or full F-15 delivery.
