## Context

Implement the reminder vertical slice against the reviewed Foundation and permanent contracts.

Reviewed packet edc70e5 is the historical program proposal; this child is now concrete and exclusively owns NC-08. Read the permanent [supported architecture](../../../docs/architecture/notification/design.md), [shared actor policy](../../../docs/architecture/notification/authorization.md), [persistence/native contracts](../../../docs/architecture/notification/persistence.md) and [program ledger](../../../docs/architecture/notification/program.md).

## Goals / Non-Goals

Accountable role: Central authorization owner. Prerequisites: foundation. One owner updates this child tasks/progress; shared hotspots require Foundation/central coordination. No named members, new event schemas, owner database access, Contest server, deployment or email activation.

## Decisions

**E01 — Freeze and generate reviewed Contest native response/state contract first.** Own `proto/contest/v1/reminder_authorization.proto; generated client; shared approved DTO mapping`. Acceptance: M2-01/Notification native review; Authorize/Resolve/report all complete binding/decision/grant/outcome recovery, no first generation deferred to integration.

**E02 — Implement same-attempt authorize/resolve/report recovery.** Own `outbound/contest; usecase/reminder`. Acceptance: All accepted R01 cases; seal-vs-authorize, no replacement under uncertainty, immutable grant and independent outcome revisions; conflicting replies fail closed.

**E03 — Implement logical aliases and independent channel coordinator.** Own `inbound/kafka/reminder*.go; postgres/reminder*.go`. Acceptance: Normal/catch-up same tuple; per-channel uniqueness; contiguous shared partition frontier and replay effects; no Contest server.

**E04 — Implement local in-app transaction recovery/deadline barrier.** Own `reminder in-app adapter; shared transaction port`. Acceptance: Strict commit cutoff, rollback/fenced-primary proof vs RECOVERING; no SMTP indeterminate state for local effect; gate execution if bound unproven.

**E05 — Verify typed outcomes and durable native recovery.** Own `own reminder/client/SQL tests`. Acceptance: R01/R02 matrix plus lost report/Resolve-stored-outcome, full-binding mismatch, out-of-order revision/conflicting evidence; real remote serialization not claimed.

**E06 — Publish client-ready and M2-01 joint acceptance handoff.** Own `own docs/progress/PR`. Acceptance: Mock client conformance enables M2-01 server development; real schedule/grant/deadline/security proof and activation remain joint owner gates.

No duplicate authorization or offset implementation; reuse Foundation ports/policy/frontier. Approved native generation happens in Foundation tooling or the first affected child adapter task after exact owner review, never first at final integration. Unapproved wire adapters stay blocked, deterministic ports/doubles enable unaffected work.

## Risks / Trade-offs

Remote/security approval and resource windows may delay affected adapters/activation. Do not invent wire fields, interpret skipped tests as evidence or claim live server readiness from doubles. Scope is 5–15 session tasks and one owner; split again before Apply if its actual work exceeds the workflow size.

## Migration Plan

Future only: additive owning Goose versions centrally allocated, flags off and no runtime DDL. Reuse the merged Foundation harness and contract manifest; do not renumber its initial migration or edit another slice files.

## Lifecycle and gates

Own independent Gate 1 before Apply, independent cross-tool/human Gate 2 and exact-head checks before merge to develop. Merge alone is not completion. Normal approved staging validation, explicit official archive authorization and postmerge CI remain required; managed activation has separate owner gates. GOV-01 explicitly approves M1-10 joint staged-evidence/dependency timing; it waives no staging, review, CI, external evidence, archive or activation requirement. See [per-child lifecycle](../../../docs/architecture/notification/program.md#lifecycle-and-governance). No merge/staging/archive is authorized in this checkpoint.
