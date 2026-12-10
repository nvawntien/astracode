## Context

Implement the email vertical slice against the reviewed Foundation and permanent contracts.

Reviewed packet edc70e5 is the historical program proposal; this child is now concrete and exclusively owns NC-05, NC-07. Read the permanent [supported architecture](../../../docs/architecture/notification/design.md), [shared actor policy](../../../docs/architecture/notification/authorization.md), [persistence/native contracts](../../../docs/architecture/notification/persistence.md) and [program ledger](../../../docs/architecture/notification/program.md).

## Goals / Non-Goals

Accountable role: Central delivery owner. Prerequisites: foundation, smtp. One owner updates this child tasks/progress; shared hotspots require Foundation/central coordination. No named members, new event schemas, owner database access, Contest server, deployment or email activation.

## Decisions

**D01 — Freeze and generate approved eligible-email native client first.** Own `proto/auth/v1/notification_recipient.proto; generated client; outbound/auth/email_recipient*.go`. Acceptance: Auth native/security review before generation; separate from Proposed moderator directory; immutable generation manifest/diff and current/ineligible/timeout doubles.

**D02 — Implement durable claims/outcomes and independent channel history.** Own `usecase/delivery; postgres/delivery*.go`. Acceptance: Atomic claim/fence/intent, acceptance/indeterminate tombstones and crash recovery; no lease-only takeover.

**D03 — Implement bounded single-launch SMTP controller.** Own `outbound/mail; cmd/smtp-attempt`. Acceptance: Accepted DATA/failed QUIT, lost final reply, cancellation/kill/reap/paused stale sender; no unmanaged credential-bearing bypass.

**D04 — Implement only proven-safe retry and recipient refresh.** Own `usecase/delivery; auth/mail adapters`. Acceptance: Reliable transient non-acceptance only; new eligible address/claim/grant within budgets; no automatic resend after accepted/indeterminate.

**D05 — Verify physical fencing/privacy/isolation under approved fixtures.** Own `own delivery/process/SMTP/SQL tests`. Acceptance: Native doubles first; actual controlled transcripts and SQL/process proof with resource approval; no addresses/body/raw errors in telemetry.

**D06 — Publish disabled-mode acceptance and readiness ledger.** Own `own docs/progress/PR`. Acceptance: CI + Auth regression; security/quota/reserved Auth capacity/managed acceptance remain pending until real evidence, never inferred from mocks.

No duplicate authorization or offset implementation; reuse Foundation ports/policy/frontier. Approved native generation happens in Foundation tooling or the first affected child adapter task after exact owner review, never first at final integration. Unapproved wire adapters stay blocked, deterministic ports/doubles enable unaffected work.

## Risks / Trade-offs

Remote/security approval and resource windows may delay affected adapters/activation. Do not invent wire fields, interpret skipped tests as evidence or claim live server readiness from doubles. Scope is 5–15 session tasks and one owner; split again before Apply if its actual work exceeds the workflow size.

## Migration Plan

Future only: additive owning Goose versions centrally allocated, flags off and no runtime DDL. Reuse the merged Foundation harness and contract manifest; do not renumber its initial migration or edit another slice files.

## Lifecycle and gates

Own independent Gate 1 before Apply, independent cross-tool/human Gate 2 and exact-head checks before merge to develop. Merge alone is not completion. Normal approved staging validation, explicit official archive authorization and postmerge CI remain required; managed activation has separate owner gates. GOV-01 explicitly approves M1-10 joint staged-evidence/dependency timing; it waives no staging, review, CI, external evidence, archive or activation requirement. See [per-child lifecycle](../../../docs/architecture/notification/program.md#lifecycle-and-governance). No merge/staging/archive is authorized in this checkpoint.
