## Context

Implement the integration vertical slice against the reviewed Foundation and permanent contracts.

Reviewed packet edc70e5 is the historical program proposal; this child is now concrete and exclusively owns NC-01, NC-06, NC-09. Read the permanent [supported architecture](../../../docs/architecture/notification/design.md), [shared actor policy](../../../docs/architecture/notification/authorization.md), [persistence/native contracts](../../../docs/architecture/notification/persistence.md) and [program ledger](../../../docs/architecture/notification/program.md).

## Goals / Non-Goals

Accountable role: Central integration owner. Prerequisites: inbox, moderation, realtime, email, reminder. One owner updates this child tasks/progress; shared hotspots require Foundation/central coordination. No named members, new event schemas, owner database access, Contest server, deployment or email activation.

## Decisions

**I01 — Assemble reviewed features without deferring Foundation tooling.** Own `container/providers; cmd/server; config`. Acceptance: Module CI/migration/harness and necessary generated clients already exist in Foundation/approved child tasks; only assembly/shared compatibility reconciliation here.

**I02 — Implement reviewed Auth private servers under Auth ownership review.** Own `Auth eligible-email/directory inbound adapters and owning approved migrations`. Acceptance: Separate secure method-scoped listener, original public RPC unchanged, complete snapshot/eligibility/privacy/isolated-capacity tests; generated schema already approved.

**I03 — Register public routes and shared frontend shell centrally.** Own `envoy/routes and gateway config; Header/AppShell; shared API glue`. Acceptance: Trusted exp provenance/route parity; unified Actor for all surfaces, no direct-header bypass; private methods never gateway exposed.

**I04 — Run owned-stack and replica/session integration acceptance.** Own `approved integration fixtures/evidence`. Acceptance: SQL/Kafka/SMTP/Auth/Frontend concurrency/recovery cases; no source server readiness inferred; managed single-replica ADR constraint retained.

**I05 — Coordinate joint remote and managed-readiness evidence.** Own `cross-owner gate ledger only`. Acceptance: M1-07/08, M1-13, M2-01 and platform evidence scoped by capability; unproven channels remain off, no circular demand for full M2-01 before client work.

**I06 — Publish runbooks/contracts and per-child evidence mapping.** Own `permanent program/contract index/codebase docs; own progress`. Acceptance: Retain accepted event/ADR bytes, classify owner gates, validate links/strict specs, map every scenario to evidence; no canonical plan edit.

**I07 — Prepare Gate 2 and actual lifecycle receipts.** Own `PR/evidence only; ledger status after genuine actions`. Acceptance: Independent cross-tool/human review, exact-head CI, approved staging/session, official archive separately authorized and postmerge CI; no general staging exemption or self-approval.

No duplicate authorization or offset implementation; reuse Foundation ports/policy/frontier. Approved native generation happens in Foundation tooling or the first affected child adapter task after exact owner review, never first at final integration. Unapproved wire adapters stay blocked, deterministic ports/doubles enable unaffected work.

## Risks / Trade-offs

Remote/security approval and resource windows may delay affected adapters/activation. Do not invent wire fields, interpret skipped tests as evidence or claim live server readiness from doubles. Scope is 5–15 session tasks and one owner; split again before Apply if its actual work exceeds the workflow size.

## Migration Plan

Future only: additive owning Goose versions centrally allocated, flags off and no runtime DDL. Reuse the merged Foundation harness and contract manifest; do not renumber its initial migration or edit another slice files.

## Lifecycle and gates

Own independent Gate 1 before Apply, independent cross-tool/human Gate 2 and exact-head checks before merge to develop. Merge alone is not completion. Normal approved staging validation, explicit official archive authorization and postmerge CI remain required; managed activation has separate owner gates. GOV-01 explicitly approves M1-10 joint staged-evidence/dependency timing; it waives no staging, review, CI, external evidence, archive or activation requirement. See [per-child lifecycle](../../../docs/architecture/notification/program.md#lifecycle-and-governance). No merge/staging/archive is authorized in this checkpoint.

## Shared REST contract ownership

This change owns the sole evolving Notification REST draft in contracts/notification.openapi.yaml and the explicitly cross-owner Problem candidate in contracts/problem-moderation.openapi.yaml. A/C propose owned-operation edits through the central contract owner with reason, compatibility, affected operation IDs/contributors, examples/tests and reviewed revision/hash. Before archive, verify actual integrated behavior and promote the finalized Notification draft by move to docs/architecture/contracts/openapi/notification.yaml, update registry/index/manifests/references and record acceptance; retain no competing editable draft. Problem canonical publication needs M1-07/M1-08 owner approval. See the permanent contract-management policy.
