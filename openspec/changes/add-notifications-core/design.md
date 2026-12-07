## Context

Contributor-executable Foundation: module/CI, migration harness, shared authorization/offset/native interfaces and A/B/C probes before feature code.

Reviewed packet edc70e5 is the historical program proposal; this child is now concrete and exclusively owns no added behavioral delta. Read the permanent [supported architecture](../../../docs/architecture/notification/design.md), [shared actor policy](../../../docs/architecture/notification/authorization.md), [persistence/native contracts](../../../docs/architecture/notification/persistence.md) and [program ledger](../../../docs/architecture/notification/program.md).

## Goals / Non-Goals

Accountable role: Central Foundation owner. Prerequisites: none beyond its own Gate 1 and separately authorized Apply. One owner updates this child tasks/progress; shared hotspots require Foundation/central coordination. No named members, new event schemas, owner database access, Contest server, deployment or email activation.

## Decisions

**F01 — Register Notification module in repository verification and required CI immediately.** Own `services/notification/go.mod; scripts/verify.sh; CI module/test matrix`. Acceptance: Go1.25.8 make test-quick/full and exact-head CI explicitly run Notification; TestFoundationDefaultDisabled passes; no silent unregistered module or business workers.

**F02 — Create reviewed owning schema/entities and migration startup contract.** Own `services/notification/migrations/ (versioned corrections, original00001 preserved); internal/domain; schema-version adapter`. Acceptance: TestFoundationSchemaInvariants and role/rollback/version-mismatch cases pass in separately approved owning SQL fixture; no runtime DDL.

**F03 — Implement shared Actor/session/visibility and exact ticket-claim primitives.** Own `internal/application/port; internal/domain/auth; inbound/http/trust adapter; approved gateway exp metadata contract`. Acceptance: TestSharedActorPolicy covers original iat/exp, token-role refresh semantics, cutoff, unsupported role, digest predicate, forged/missing expiry and unavailable revocation; no business handlers.

**F04 — Provide transactional effect/disposition and contiguous partition frontier infrastructure.** Own `internal/adapter/inbound/kafka/base; internal/application/port; postgres transaction/disposition helpers`. Acceptance: TestPartitionFrontier blocks later completion, handles observed numeric gaps, unsupported/malformed durable disposition and rebalance generation; permanent raw/identity fixture conformance passes.

**F05 — Freeze shared native DTOs and reviewed generation tooling before clients.** Own `internal/application/port; contracts manifest; generation targets and approved proto/package ownership registry`. Acceptance: Pinned protoc/plugins generation and regeneration-diff check pass for approved contract sets; unapproved external sets fail explicitly and are not imported; first approved client generation belongs here or affected child first adapter task, never integration.

**F06 — Publish deterministic doubles and executable A/B/C contract probes.** Own `internal/testkit; internal/contracttest/inbox; internal/contracttest/moderation; internal/contracttest/realtime`. Acceptance: Each make test-notification-unit SLICE=inbox/moderation/realtime command compiles/runs meaningful shared-policy/transaction/event/session probes without remote services or fixtures.

**F07 — Register migration/owning-DB harness and slice test commands.** Own `scripts/test-notification-postgres.sh; Makefile notification unit/db targets; scripts/test-postgres-integration.sh registration`. Acceptance: Reviewed make test-notification-db SLICE=... entrypoints exist and reject missing resource opt-in/incorrect marker; approved foundation SQL run records source/limits/cleanup; skipped tests are not PASS evidence.

**F08 — Wire disabled service composition and core contract/CI checks.** Own `internal/container; cmd/server; config; generation/contract CI checks; private listener test setup; explicitly approved R10 release/managed/staging source extension`. Acceptance: TestNoWorkersUnderDefaultFlags, ingress/schema health and cleanup tests pass; no public feature route or SMTP starts; API/proto/206 checks and approved generated-diff check run in CI from Foundation.

**F09 — Publish F-READY candidate evidence and lifecycle publication recipe.** Own `Foundation README; permanent ledger candidate receipt; gate checklist`. Acceptance: All three slice probes, quick/full, locked contracts, SQL harness and exact-head CI pass; candidate commit recorded, actual ready_commit remains null until genuine merge/staging/archive/postmerge receipts.

No duplicate authorization or offset implementation; reuse Foundation ports/policy/frontier. Approved native generation happens in Foundation tooling or the first affected child adapter task after exact owner review, never first at final integration. Unapproved wire adapters stay blocked, deterministic ports/doubles enable unaffected work.

## Risks / Trade-offs

Remote/security approval and resource windows may delay affected adapters/activation. Do not invent wire fields, interpret skipped tests as evidence or claim live server readiness from doubles. Scope is 5–15 session tasks and one owner; split again before Apply if its actual work exceeds the workflow size.

## Migration Plan

Future only: additive owning Goose versions centrally allocated, flags off and no runtime DDL. Foundation must register module checks, migration harness, codegen/check entrypoints and all three slice probes before F-READY. It enables no business route/worker.

## Lifecycle and gates

Own independent Gate 1 before Apply, independent cross-tool/human Gate 2 and exact-head checks before merge to develop. Merge alone is not completion. Normal approved staging validation, explicit official archive authorization and postmerge CI remain required; managed activation has separate owner gates. GOV-01 explicitly approves M1-10 joint staged-evidence/dependency timing; it waives no staging, review, CI, external evidence, archive or activation requirement. See [per-child lifecycle](../../../docs/architecture/notification/program.md#lifecycle-and-governance). No merge/staging/archive is authorized in this checkpoint.

Foundation F08 runs permanent contract/lifecycle commands and synthetic lifecycle fixtures. The proposal-only snapshot validator is deliberately excluded from implementation CI. Shared REST draft stays with Final Integration; Foundation archives retain the stable permanent contract index and published revision/hash.

## Focused Gate 2 acceptance corrections

R09–R11 reopen F02/F04/F07/F08/F09. [NULL/identity SQL cases](../../../docs/architecture/notification/evidence/add-notifications-core/sql-reproductions.md)
and a hardened single-supervisor fixture require new separately authorized SQL acceptance. The self-owned package
and [bounded staging extension proposal](../../../docs/architecture/notification/delivery/README.md) establish the exact additional Platform/release
approval dependency. Shared delivery wiring is not implemented without it. No staging exemption or feature scope expansion.

## Authorized R10 source execution

Independent R09/R11 PASS and R10 scope PASS at b058120 were supplied by the Orchestrator; source implementation
is now authorized within F08/F09. Historical records remain untouched. Explicit release v1/v2 profiles preserve
old receipts; only v2 S2 has the inactive Notification workload. Protected-main executor promotion, OCI publication,
managed bootstrap/migrations, actual certificates/role/fencing/admission/shutdown/staging and normal lifecycle
remain separately gated. DEV-READY is separately approved for local A/B/C after each own Gate1/Apply, with
no feature merge/staging/archive/activation before required Foundation dependencies. See permanent onboarding.
