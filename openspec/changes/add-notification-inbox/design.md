## Context

Implement the inbox vertical slice against the reviewed Foundation and permanent contracts.

Reviewed packet edc70e5 is the historical program proposal; this child is now concrete and exclusively owns NC-02. Read the permanent [supported architecture](../../../docs/architecture/notification/design.md), [shared actor policy](../../../docs/architecture/notification/authorization.md), [persistence/native contracts](../../../docs/architecture/notification/persistence.md) and [program ledger](../../../docs/architecture/notification/program.md).

## Goals / Non-Goals

Accountable role: Member 2 — accountable Inbox backend owner; Member 4 implements A04 UI. Prerequisites: foundation. One owner updates this child tasks/progress; shared hotspots require Foundation/central coordination. No GitHub identities are fabricated; no new event schemas, other-owner database access, Contest server, deployment or email activation.

## Decisions

**A01 — Implement one-snapshot page/unread/version queries.** Own `notification usecase/inbox; postgres/inbox*.go and recipient_state*.go`. Acceptance: TestInboxSnapshotConsistency races insert/read/list; one shared owner/digest predicate before totals/pagination; empty page and exact decimal version.

**A02 — Implement three owned REST operations using shared Actor policy.** Own `inbound/http/handler/inbox; application/usecase/inbox`. Acceptance: API-01..05/10/11; malformed/foreign/staff/anonymous cases; no current-role RPC or custom authorization copy.

**A03 — Implement idempotent read with current snapshot response.** Own `postgres/inbox_read*.go; application/usecase/inbox`. Acceptance: TestReadRetryAfterMutation retains first read_at, no second version bump; returns current coherent version/unread_count after insert/read races.

**A04 — Build inbox/UI with scope-bound monotonic state.** Own `website/src/features/notifications excluding centrally shared stream wiring; src/app/notifications/page.tsx`. Acceptance: API-12/14; ignore lower version and previous credential-scope responses; clear state/close stream on logout/role/user switch; no blind count decrements.

**A05 — Verify owned SQL, authorization and frontend contracts.** Own `own inbox repository/HTTP/Vitest tests`. Acceptance: make test-notification-unit SLICE=inbox; authorized make test-notification-db SLICE=inbox; concurrent read/insert/retry, safe detail-unavailable and 40+ API example conformance.

**A06 — Publish evidence/docs and request independent Gate 2.** Own `own README/progress and PR evidence`. Acceptance: make test-quick/full, exact-head CI, scenario references and disabled/public integration gate ledger; no staging/archive/activation claim before actual receipts.

No duplicate authorization or offset implementation; reuse Foundation ports/policy/frontier. Approved native generation happens in Foundation tooling or the first affected child adapter task after exact owner review, never first at final integration. Unapproved wire adapters stay blocked, deterministic ports/doubles enable unaffected work.

## Risks / Trade-offs

Remote/security approval and resource windows may delay affected adapters/activation. Do not invent wire fields, interpret skipped tests as evidence or claim live server readiness from doubles. Scope is 5–15 session tasks and one owner; split again before Apply if its actual work exceeds the workflow size.

## Migration Plan

Future only: additive owning Goose versions centrally allocated, flags off and no runtime DDL. Reuse the merged Foundation harness and contract manifest; do not renumber its initial migration or edit another slice files.

## Lifecycle and gates

Own independent Gate 1 before Apply, independent cross-tool/human Gate 2 and exact-head checks before merge to develop. Merge alone is not completion. Normal approved staging validation, explicit official archive authorization and postmerge CI remain required; managed activation has separate owner gates. GOV-01 explicitly approves M1-10 joint staged-evidence/dependency timing; it waives no staging, review, CI, external evidence, archive or activation requirement. See [per-child lifecycle](../../../docs/architecture/notification/program.md#lifecycle-and-governance). No merge/staging/archive is authorized in this checkpoint.

## Execution assignment and DEV-READY boundaries

A01–A06; Member 2 implements A01–A03/A05–A06 and owns all accounting; Member 4 implements A04. The [handoff index](../../../docs/architecture/notification/handoff/README.md)
and [child review packet](../../../docs/architecture/notification/handoff/gate1-inbox.md) define disjoint files, task sequences, tests and blocked-to-next-task routing.
F-READY remains preferred; approved limited DEV-READY is a conditional local exception only after own Gate 1/Apply.
The current M0-14 exclusive host window prevents new local tests/builds/fixtures until release. No feature merge,
staging, archive or activation is authorized; no shared contract or behavioral delta changed.
