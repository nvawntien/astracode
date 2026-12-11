## Context
Based on `docs/codebase/ARCHITECTURE.md`, `FLOWS.md`, `DATA.md`, `DEVELOPMENT.md` and accepted ADR-0007 ownership and §4. Existing `pkg/contenttrack.TrackAccess` at d611bafc is the policy dependency. Membership PRs are independent; no import from them is needed. Official issue: #135.

## Goals / Non-Goals
Deliver actual domain/application rules without a new process or framework. No runtime persistence, events, producer/backfill, gateway, migration, frontend, generic LMS or subroadmap support. Quiz contract e9c75187 is a handoff only, not runtime readiness.

## Decisions
- Isolated `go-judge-system/services/learning` module, Go 1.25.8, local replace to `../../pkg`, tested with GOWORK=off. No workspace edits.
- Flat definitions have an author-ordered node slice. Graph validation rejects duplicate/missing/self/cyclic edges before writes; mixed item identity is (kind, ID). Resource URLs allow absolute HTTP(S) without credentials, not embedded material or fetches.
- Domain completion derives from reading marks and a per-user solved set. Solved facts are monotonic and idempotent in this initial model; rejudge/correction/replay semantics need an owner contract before event adapter work. No client operation can mark practice solved. Empty practice means reading-only completion.
- A single transaction port owns canonical roadmap, reading/follow state and solved projection operations. Its future learning_db adapter must provide a consistent transaction and serialize competing definition/progress mutations. Rollback on callback errors is required. There is no production in-memory repository; tests provide a rollback-capable fake.
- Learner reads require publication for all roles. Only staff can save definitions; Moderator owns updates, Admin can update any. Authoring is the explicit privileged mutation path, never an unpublished learner-read bypass. Track remains immutable on update. Definition replacement retains reading marks for stable node IDs; authors must allocate a fresh node ID for materially changed readings. Removed-node marks are ignored.
- Safe node summaries include identity/title/prerequisite edges and counts/eligibility. Optional private sections are constructed only for Full and eligible nodes. Continue Learning uses the same projection builder and returns safe next-node identity/title only. No raw definition leaves a learner use case. Recheck TrackAccess per call using explicit now, including exact expiry.
- NON-BREAKING internal contract: application Actor is verified identity/role/expiry supplied by a future trusted adapter. Public read and node methods return projections; Follow/MarkReading use actor identity; ApplySolved is a separate trusted-owner entry point. It must never be wired to a learner route. Repository errors propagate and no listener currently exposes these methods.

## Risks / Trade-offs
- No durable adapter → no deployable service or durability claim. Future schema uses learning_db and owning versioned Goose migrations, never another service's tables.
- Publication/entitlement may change → transaction consistency and fresh explicit time protect this slice; authenticated gateway/revocation integration is a future adapter gate.
- Practice references have no live metadata or validation against owners → only typed references here; future Problem batch metadata degrades to structure/progress on unavailability under ADR-0007. No private quiz answers or testcases are stored.
- No event producer is added → node completion is computed; durable node-completed publication requires approved envelope/outbox and deduplication contracts.

## Doc impact and follow-up
This change folder records all design/spec/progress documentation; no canonical docs/spec edits. Future integration must update service/data/flow docs with actual runtime ownership and routes through Codex3. Runtime tasks remain unchecked and cannot be accepted from module test evidence.

The full Learning feature is already user-authorized. Remaining runtime tasks need normal ownership, contracts and integration coordination, not another user approval. This delegated worktree implements only the initial new-module domain/application slice.
