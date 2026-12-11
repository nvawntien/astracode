## Context
Based on `docs/codebase/ARCHITECTURE.md`, `FLOWS.md`, `DATA.md`, `DEVELOPMENT.md` and accepted ADR-0007 ownership and §4. Existing `pkg/contenttrack.TrackAccess` at d611bafc is the policy dependency. Membership PRs are independent; no import from them is needed. Official issue: #135.

## Goals / Non-Goals
Deliver actual domain/application rules and the task 2.1 PostgreSQL adapter without a new process or framework. The initial slice excluded persistence; this next slice implements it with a candidate schema. Applied/numbered migration integration, events, producer/backfill, gateway, frontend, generic LMS and subroadmaps remain outside this delegated slice. Quiz contract e9c75187 is a handoff only, not runtime readiness.

## Decisions
- Isolated `go-judge-system/services/learning` module, Go 1.25.8, local replace to `../../pkg`, tested with GOWORK=off. No workspace edits.
- Flat definitions have an author-ordered node slice. Graph validation rejects duplicate/missing/self/cyclic edges before writes; mixed item identity is (kind, ID). Resource URLs allow absolute HTTP(S) without credentials, not embedded material or fetches.
- Domain completion derives from reading marks and a per-user solved set. Solved facts are monotonic and idempotent in this initial model; rejudge/correction/replay semantics need an owner contract before event adapter work. No client operation can mark practice solved. Empty practice means reading-only completion.
- A single transaction port owns canonical roadmap, reading/follow state and solved projection operations. The learning_db adapter provides a consistent transaction and serializes competing definition/progress/fact mutations. Rollback on callback errors is required. There is no production in-memory repository; tests provide a rollback-capable fake.
- Learner reads require publication for all roles. Only staff can save definitions; Moderator owns updates, Admin can update any. Authoring is the explicit privileged mutation path, never an unpublished learner-read bypass. Track remains immutable on update. Definition replacement retains reading marks for stable node IDs; authors must allocate a fresh node ID for materially changed readings. Removed-node marks are ignored.
- Safe node summaries include identity/title/prerequisite edges and counts/eligibility. Optional private sections are constructed only for Full and eligible nodes. Continue Learning uses the same projection builder and returns safe next-node identity/title only. No raw definition leaves a learner use case. Recheck TrackAccess per call using explicit now, including exact expiry.
- NON-BREAKING internal contract: application Actor is verified identity/role/expiry supplied by a future trusted adapter. Public read and node methods return projections; Follow/MarkReading use actor identity; ApplySolved is a separate trusted-owner entry point. It must never be wired to a learner route. Repository errors propagate and no listener currently exposes these methods.

## Risks / Trade-offs
- Adapter and candidate schema are implemented; no process or numbered migration is integrated yet. The schema belongs to learning_db and must become an owning versioned Goose migration, never accessing another service's tables.
- Publication/entitlement may change → transaction consistency and fresh explicit time protect this slice; authenticated gateway/revocation integration is a future adapter gate.
- Practice references have no live metadata or validation against owners → only typed references here; future Problem batch metadata degrades to structure/progress on unavailability under ADR-0007. No private quiz answers or testcases are stored.
- No event producer is added → node completion is computed; durable node-completed publication requires approved envelope/outbox and deduplication contracts.

## Doc impact and follow-up
This change folder records all design/spec/progress documentation; no canonical docs/spec edits. Future integration must update service/data/flow docs with actual runtime ownership and routes through Codex3. Runtime tasks remain unchecked and cannot be accepted from module test evidence.

The full Learning feature is already user-authorized. Remaining runtime tasks need normal ownership, contracts and integration coordination, not another user approval. This increment adds the PostgreSQL adapter after the initial domain/application slice; runtime integration remains incomplete.


## Task 2.1 PostgreSQL persistence slice
- NON-BREAKING: implements the existing Store/Tx ports using database/sql and the existing pinned pgx v5.6.0; no business use cases, API/event contracts or shared modules change.
- One SQL transaction uses READ COMMITTED and takes a fixed transaction-scoped PostgreSQL advisory lock before any data reads/writes. All adapter instances use the same lock in the owning Learning database. Queries after lock acquisition observe the previous holder's commit. This covers absent-ID Create, definition/publication, progress read-modify-write, Continue across multiple roadmaps, and user-wide solved facts shared across roadmaps.
- This initial choice serializes ALL adapter transactions, including reads. It sacrifices parallel throughput for simple correctness without callback retries, generic lock ordering or process-local mutexes. Future throughput work must preserve this whole consistency boundary. Direct writers outside the adapter must coordinate the same protocol; migrations run while service traffic is stopped.
- Callback, SQL, context and commit errors propagate; deferred rollback releases locks on errors/panics. Callbacks run once. Commit connection failures can leave the outcome unknown; no automatic retry claims certainty.
- Three owning tables persist ordered nodes/private sections as JSONB, per-user/per-roadmap follow and reading maps, and solved identities (user, kind, item). No UUID restriction or cross-service FKs. Progress deliberately has no roadmap/node FK so absent/hidden unfollow and retained reading marks continue to work. Facts need no roadmap to exist.
- Candidate Goose-compatible Up/Down SQL is contracts/learning-schema.sql. Issue #135 records proposal learning00001 for Codex1; this change neither selects nor installs an applied migration number or schema-version expectation. Tests apply the exact candidate to a disposable PostgreSQL 15.6 database with a DML-only runtime role; they do not establish numbered Goose lifecycle readiness.
- Task 2.1 stays unchecked until actual numbered migration integration. Tasks 2.2/2.3 remain unchanged and incomplete. Existing domain/application behavior is preserved.
