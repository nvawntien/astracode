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

## Generic transport and service-owned adapter boundary

The `pkg/mailtransport` package implements one synchronous SMTP attempt with caller-supplied context,
validated relay configuration and an in-memory envelope/message. A minimal internal Go port is conceptually
`Send(ctx, envelope, message) -> (Outcome, cleanupCategory, error)`; concrete names remain implementation
choices. Outcome represents accepted final DATA, known transient non-acceptance, known permanent non-acceptance,
or indeterminate execution; cleanup/QUIT status is separately represented. It must never return raw recipient,
message, credentials or server response text in telemetry. The package has no templates, token links, Auth or
Notification policy, persistence, scheduler, retry controller or shared worker pool. Credentials/config remain
separate caller-owned instances. This is a NON-BREAKING internal refactor, not a new service or SMTP vendor.

Auth's existing `outbound.MailProvider` two methods remain unchanged. The Auth adapter retains both HTML
templates, verification fragment/reset query link generation, sender/message validation, SMTP config validation,
admission/abuse policy and public response behavior. It renders the message and delegates only protocol work.
Preserve its current observable error mapping including successful DATA followed by failed QUIT: Auth still
returns the relevant failure; Notification can separately observe accepted DATA and avoid an automatic resend.
Any exception needs a separately reviewed Auth behavior change. Notification delivery policy and caller-owned
claims/recovery remain D01–D06, not this package.

## Protocol evidence and bounds

Use a caller context and the smaller of caller deadline and configured SMTP timeout; bound dial, TLS handshake,
read, write and cleanup. Cancellation closes the active connection and joins cleanup so callers do not release
execution ownership while work might remain. Verify certificates and hostname; preserve the existing `none`,
`starttls`, `tls` configuration validation and release-mode encryption/authentication rules. Do not add fallback
that weakens TLS or permit insecure credentials. No runtime resources or credentials are provisioned here.

Positive final DATA response establishes relay acceptance even if QUIT later fails; relay handoff is not mailbox
delivery. Definitive transient/permanent SMTP rejection is distinguished only with reliable protocol evidence;
a lost final DATA reply or started execution without authoritative outcome is indeterminate. No automatic retry
is introduced. Preserve sanitized outcome/cleanup categories while avoiding SMTP raw diagnostics in telemetry.
Auth adapters retain their legacy observable error path without discarding the generic acceptance evidence.

## Source and regression boundaries

Current `smtp_provider.go` renders the templates and links, validates config, dials with DialContext, installs a
socket deadline, handles TLS/STARTTLS with ServerName and TLS 1.2 minimum, writes DATA, waits for Close's final
reply then returns Quit error. Existing code does not separately close on context cancellation after dial nor
bound the socket by the earlier caller deadline; those mechanics need measured tests, not assumed behavior.
`outbound/mail.go` defines the two Auth-facing methods. Registration, resend, forgot/reset and `auth_abuse.go`
own admission, token and enumeration behavior; keep those boundaries intact. See existing provider/config/usecase
tests and controlled loopback SMTP transcripts; no production mailbox or managed credentials are needed.

## Risks / Trade-offs

Remote/security approval and resource windows may delay affected adapters/activation. Do not invent wire fields, interpret skipped tests as evidence or claim live server readiness from doubles. Scope is 5–15 session tasks and one owner; split again before Apply if its actual work exceeds the workflow size.

## Migration Plan

Future only: additive owning Goose versions centrally allocated, flags off and no runtime DDL. Reuse the merged Foundation harness and contract manifest; do not renumber its initial migration or edit another slice files.

## Lifecycle and gates

Own independent Gate 1 before Apply, independent cross-tool/human Gate 2 and exact-head checks before merge to develop. Merge alone is not completion. Normal approved staging validation, explicit official archive authorization and postmerge CI remain required; managed activation has separate owner gates. Shared SMTP retains its own Auth owner review, controlled staging and archive; GOV-01 does not waive these obligations. See [per-child lifecycle](../../../docs/architecture/notification/program.md#lifecycle-and-governance). No merge/staging/archive is authorized in this checkpoint.
