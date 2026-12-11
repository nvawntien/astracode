## Context

Behavior-preserving shared SMTP refactor prerequisite with independent Auth policy.

Reviewed packet edc70e5 is the historical program proposal; this child is now concrete and exclusively owns no added behavioral delta. Read the permanent [supported architecture](../../../docs/architecture/notification/design.md), [shared actor policy](../../../docs/architecture/notification/authorization.md), [persistence/native contracts](../../../docs/architecture/notification/persistence.md) and [program ledger](../../../docs/architecture/notification/program.md).

## Goals / Non-Goals

Accountable role: Central Auth/shared-transport owner. Prerequisites: none beyond its own Gate 1 and separately authorized Apply. One owner updates this child tasks/progress; shared hotspots require Foundation/central coordination. No named members, new event schemas, owner database access, Contest server, deployment or email activation.

## Decisions

**S01 — Extract generic protocol port/mechanics without Notification policy.** Own `pkg/mailtransport; Auth mail adapter`. Acceptance: Auth verification/reset adapter API/templates/links/policies retained; Notification remains separate; no new service.

**S02 — Bound dial/TLS/I/O/cancellation/cleanup.** Own `pkg/mailtransport tests/adapters`. Acceptance: Certificate verification, minimum caller/socket deadlines, cancel-close and joined cleanup; no global Auth-policy change.

**S03 — Classify positive DATA and QUIT/uncertainty separately.** Own `pkg/mailtransport protocol evidence`. Acceptance: Accepted DATA survives QUIT failure for Notification classification; dropped final reply indeterminate; no raw sensitive errors.

**S04 — Prove Auth adapter regression compatibility.** Own `Auth outbound mail tests and owning usecase regressions`. Acceptance: Existing verification/reset suites plus controlled transcripts pass; any observable Auth policy change needs separate approved scope.

**S05 — Publish refactor evidence and normal lifecycle gates.** Own `own docs/progress/PR`. Acceptance: pkg/Auth tests/race/vet/full/CI and owner review; controlled staging Auth mail verification before archive; no managed email/resources authorized now.

No duplicate authorization or offset implementation; reuse Foundation ports/policy/frontier. Approved native generation happens in Foundation tooling or the first affected child adapter task after exact owner review, never first at final integration. Unapproved wire adapters stay blocked, deterministic ports/doubles enable unaffected work.

## Risks / Trade-offs

Remote/security approval and resource windows may delay affected adapters/activation. Do not invent wire fields, interpret skipped tests as evidence or claim live server readiness from doubles. Scope is 5–15 session tasks and one owner; split again before Apply if its actual work exceeds the workflow size.

## Migration Plan

Future only: additive owning Goose versions centrally allocated, flags off and no runtime DDL. Reuse the merged Foundation harness and contract manifest; do not renumber its initial migration or edit another slice files.

## Lifecycle and gates

Own independent Gate 1 before Apply, independent cross-tool/human Gate 2 and exact-head checks before merge to develop. Merge alone is not completion. Normal approved staging validation, explicit official archive authorization and postmerge CI remain required; managed activation has separate owner gates. GOV-01 explicitly approves M1-10 joint staged-evidence/dependency timing; it waives no staging, review, CI, external evidence, archive or activation requirement. See [per-child lifecycle](../../../docs/architecture/notification/program.md#lifecycle-and-governance). No merge/staging/archive is authorized in this checkpoint.
