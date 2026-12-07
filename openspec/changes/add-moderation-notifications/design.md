## Context

Implement the moderation vertical slice against the reviewed Foundation and permanent contracts.

Reviewed packet edc70e5 is the historical program proposal; this child is now concrete and exclusively owns NC-03, NC-04. Read the permanent [supported architecture](../../../docs/architecture/notification/design.md), [shared actor policy](../../../docs/architecture/notification/authorization.md), [persistence/native contracts](../../../docs/architecture/notification/persistence.md) and [program ledger](../../../docs/architecture/notification/program.md).

## Goals / Non-Goals

Accountable role: Member 3 — accountable Moderation/Digest owner. Prerequisites: foundation. One owner updates this child tasks/progress; shared hotspots require Foundation/central coordination. No GitHub identities are fabricated; no new event schemas, other-owner database access, Contest server, deployment or email activation.

## Decisions

**B01 — Implement author outcome mapping from accepted facts.** Own `usecase/moderation; inbound/kafka/moderation*.go`. Acceptance: Problem/Quiz approval/changes/rejection/failed-precheck only; safe controlled references; passed/system_error has no failure notice.

**B02 — Apply atomic receipts/effects through shared partition infrastructure.** Own `postgres/moderation_effect*.go; moderation consumer adapter`. Acceptance: Concurrent duplicate/version replay/commit-offset gap; known-field conflict quarantine; no direct MarkMessage on a later unresolved partition record.

**B03 — Implement approved-direction daily scheduler with advisory-lock ownership.** Own `usecase/digest; postgres/digest_batches*.go`. Acceptance: TestDigestAdvisoryLock requires dedicated session while running; loss cancels/fences writes; 09:00 due, [09:00,09:15), Pending+claimed-undecided, zero closes daily batch.

**B04 — Generate reviewed count/directory clients before adapter implementation.** Own `approved proto/auth/v1/moderator_directory.proto; proto/problem/v1/review_digest.proto; generated clients; outbound/auth and problem digest adapters`. Acceptance: Blocked only for wire adapters until ADR0015/native owners approve exact contracts; pinned generation/diff check plus deterministic lost/expired/incomplete snapshot doubles; do not invent wire or wait for real servers to write B01/B02.

**B05 — Implement frozen daily evidence and unique restartable fanout.** Own `postgres/digest*.go; usecase/digest`. Acceptance: No partial directory complete; immutable successful snapshots; daily recipient uniqueness; concurrent controller/restart/cutoff and uncertain commit recovery; no historical batch catch-up.

**B06 — Verify moderation/digest privacy and owning SQL races.** Own `own moderation/digest tests`. Acceptance: make test-notification-unit SLICE=moderation; separately approved make test-notification-db SLICE=moderation; source outages differ from zero, no raw details/PII, owner-role/snapshot/cutoff cases.

**B07 — Publish evidence and source-readiness gates.** Own `own docs/progress/PR`. Acceptance: CI and scenario coverage pass; real Problem counts/details/quiz producer/Auth directory remain explicit activation gates, not fabricated from doubles; normal lifecycle receipts required.

No duplicate authorization or offset implementation; reuse Foundation ports/policy/frontier. Approved native generation happens in Foundation tooling or the first affected child adapter task after exact owner review, never first at final integration. Unapproved wire adapters stay blocked, deterministic ports/doubles enable unaffected work.

## Risks / Trade-offs

Remote/security approval and resource windows may delay affected adapters/activation. Do not invent wire fields, interpret skipped tests as evidence or claim live server readiness from doubles. Scope is 5–15 session tasks and one owner; split again before Apply if its actual work exceeds the workflow size.

## Migration Plan

Future only: additive owning Goose versions centrally allocated, flags off and no runtime DDL. Reuse the merged Foundation harness and contract manifest; do not renumber its initial migration or edit another slice files.

## Lifecycle and gates

Own independent Gate 1 before Apply, independent cross-tool/human Gate 2 and exact-head checks before merge to develop. Merge alone is not completion. Normal approved staging validation, explicit official archive authorization and postmerge CI remain required; managed activation has separate owner gates. GOV-01 explicitly approves M1-10 joint staged-evidence/dependency timing; it waives no staging, review, CI, external evidence, archive or activation requirement. See [per-child lifecycle](../../../docs/architecture/notification/program.md#lifecycle-and-governance). No merge/staging/archive is authorized in this checkpoint.

## Execution assignment and DEV-READY boundaries

B01–B07 assigned to Member 3. The [handoff index](../../../docs/architecture/notification/handoff/README.md)
and [child review packet](../../../docs/architecture/notification/handoff/gate1-moderation.md) define disjoint files, task sequences, tests and blocked-to-next-task routing.
F-READY remains preferred; approved limited DEV-READY is a conditional local exception only after own Gate 1/Apply.
The current M0-14 exclusive host window prevents new local tests/builds/fixtures until release. No feature merge,
staging, archive or activation is authorized; no shared contract or behavioral delta changed.
