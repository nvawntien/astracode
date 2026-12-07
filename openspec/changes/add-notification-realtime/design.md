## Context

Implement the realtime vertical slice against the reviewed Foundation and permanent contracts.

Reviewed packet edc70e5 is the historical program proposal; this child is now concrete and exclusively owns NTF-RT01, NTF-RT02, NTF-RT03. Read the permanent [supported architecture](../../../docs/architecture/notification/design.md), [shared actor policy](../../../docs/architecture/notification/authorization.md), [persistence/native contracts](../../../docs/architecture/notification/persistence.md) and [program ledger](../../../docs/architecture/notification/program.md).

## Goals / Non-Goals

Accountable role: Member 1 — accountable Realtime owner. Prerequisites: foundation. One owner updates this child tasks/progress; shared hotspots require Foundation/central coordination. No GitHub identities are fabricated; no new event schemas, other-owner database access, Contest server, deployment or email activation.

## Decisions

**C01 — Issue/verify Notification tickets through shared session policy.** Own `usecase/realtime; handler/realtime ticket files`. Acceptance: Original session_iat/session_exp and role; exp=min(now+60,session_exp), wrong purpose/owner/cutoff/unavailable negatives; never renew authority.

**C02 — Implement coherent snapshot and durable version polling.** Own `postgres/revision*.go; outbound/stream`. Acceptance: Same predicate as REST; snapshot unread/version; committed changes only; bounded one poll per active owner per replica.

**C03 — Implement bounded SSE output and cleanup.** Own `handler/realtime stream files; outbound/stream`. Acceptance: Fresh session/expiry/revocation checks before private output and heartbeat; session-expiry close, 5min cap, Origin/slot/slow-client/write-failure cleanup.

**C04 — Build deterministic reconnect and two-replica fixtures.** Own `own realtime/testkit fixture extensions only`. Acceptance: Snapshot repairs missed state, Last-Event-ID not replay, old-scope responses ignored; local two-replica test does not enable managed replicas contrary to ADR0007 §5.5.

**C05 — Verify authorization transition/concurrency acceptance.** Own `own realtime tests`. Acceptance: make test-notification-unit SLICE=realtime; authorized make test-notification-db SLICE=realtime; role/session/cutoff/pause/owner mismatch and coalescing/race cases.

**C06 — Publish visibility/resource evidence and Gate 2 packet.** Own `own docs/progress/PR`. Acceptance: Measured authorized replica p95/cleanup evidence and exact-head CI; no rewrite of Submission SSE, no managed multi-replica or route activation without owners.

No duplicate authorization or offset implementation; reuse Foundation ports/policy/frontier. Approved native generation happens in Foundation tooling or the first affected child adapter task after exact owner review, never first at final integration. Unapproved wire adapters stay blocked, deterministic ports/doubles enable unaffected work.

## Risks / Trade-offs

Remote/security approval and resource windows may delay affected adapters/activation. Do not invent wire fields, interpret skipped tests as evidence or claim live server readiness from doubles. Scope is 5–15 session tasks and one owner; split again before Apply if its actual work exceeds the workflow size.

## Migration Plan

Future only: additive owning Goose versions centrally allocated, flags off and no runtime DDL. Reuse the merged Foundation harness and contract manifest; do not renumber its initial migration or edit another slice files.

## Lifecycle and gates

Own independent Gate 1 before Apply, independent cross-tool/human Gate 2 and exact-head checks before merge to develop. Merge alone is not completion. Normal approved staging validation, explicit official archive authorization and postmerge CI remain required; managed activation has separate owner gates. GOV-01 explicitly approves M1-10 joint staged-evidence/dependency timing; it waives no staging, review, CI, external evidence, archive or activation requirement. See [per-child lifecycle](../../../docs/architecture/notification/program.md#lifecycle-and-governance). No merge/staging/archive is authorized in this checkpoint.

## Execution assignment and DEV-READY boundaries

C01–C06 assigned to Member 1. The [handoff index](../../../docs/architecture/notification/handoff/README.md)
and [child review packet](../../../docs/architecture/notification/handoff/gate1-realtime.md) define disjoint files, task sequences, tests and blocked-to-next-task routing.
F-READY remains preferred; approved limited DEV-READY is a conditional local exception only after own Gate 1/Apply.
The current M0-14 exclusive host window prevents new local tests/builds/fixtures until release. No feature merge,
staging, archive or activation is authorized; no shared contract or behavioral delta changed.
