# ADR-0009 — Email delivery for notifications

| Field | Value |
|---|---|
| Status | Proposed |
| Date | 2026-12-03 |
| Milestone | M1-11 |
| Requirements | F-21, NFR-A04, NFR-R04, NFR-S08, NFR-S13 |
| Implementation | M1-10 adds the Notification email channel. M2-01 produces the contest reminder event. |
| Review | Orchestrator and Auth, Notification and deployment owners |

## Context

F-21 requires both in-app and email reminders for registered contest participants. M1-11 selects the transport for the email channel in M1-10. The first use is the reminder from M2-01. The contest owns reminder timing and recipient selection. See [F-21](../../product/prd.md#f-21-notifications--must-core-events--new) and the [delivery plan](../../product/delivery-plan.md#m1--community-core-and-premium).

Auth sends verification and password reset emails through a private Go adapter. The adapter combines account templates and link generation with SMTP transport, including authenticated TLS or STARTTLS in release mode. The account mail port cannot send an arbitrary notification, and Notification cannot import Auth's internal package. A generic SMTP transport can be shared while each service owns its message policy and templates. Local Compose already has MailHog. The existing Auth SMTP evidence covers operator-side authentication and rehearsed egress configuration. It does not establish delivery or capacity for Notification. [Auth mail port](../../../services/auth/internal/application/port/outbound/mail.go) · [Auth SMTP adapter](../../../services/auth/internal/adapter/outbound/mail/smtp_provider.go) · [Local Compose](../../../docker-compose.yml) · [Staging evidence](../../evidence/m0-13-phase-a.md#s3-initial-compute-outcome-and-protected-bootstrap-preparation-ed-01-ed-05-ed-06-ed-08)

## Options

| Option | Benefits | Costs and limitations |
|---|---|---|
| **Reuse the SMTP transport (proposed)** | Reuses the existing transport approach and local MailHog. Auth and Notification can use separate SMTP credentials and send independently. | Requires extracting only the transport with Auth regression coverage and validating Notification's sender, egress and relay quota. SMTP has no request idempotency key and can leave acceptance uncertain. |
| Use a transactional email provider API for Notification | A suitable API may offer idempotency keys and delivery status that help recover from ambiguous handoffs. | Requires provider setup, verified sender, separate credentials, privacy and cost review, and a new adapter. Idempotency scope and expiry, rate limits and delivery reporting depend on the provider and must be verified. |

## Decision

**Use a shared SMTP transport for the first Notification email channel.** M1-10 should extract the generic transport from Auth into a package usable by both services. Keep Auth's account templates, token links and send policy in Auth. Notification owns its contest reminder templates and send policy. Both services call the transport from their own adapters and use separately scoped sender credentials. Use MailHog for local tests. Managed Notification sending requires separately approved sender credentials, authenticated TLS with certificate verification, approved egress and a relay quota that fits the expected reminder burst. [Credential handling](../../DEPLOYMENT.md#node-ownership-boundary) · [Availability and privacy requirements](../../product/nfr.md)

### Recipient resolution

Contest supplies the registered recipient's `user_id` in the reminder event. Notification resolves the current address just before sending and passes it to the relay in memory. As proposed in [ADR-0005](0005-api-and-event-conventions.md#3-domain-events), Kafka carries user IDs and excludes email addresses. Notification does not store the address in its own database or include it in its outbox, logs, traces, or metric labels. Redact errors from SMTP and recipient lookup because an upstream error can contain an address or message data.

Use a private Auth lookup by user ID from the Notification background worker. Auth remains the source of truth for the verified address and returns it only for an active, verified, non-suspended account. Require encrypted transport and authenticated service identity scoped to Notification. Expose only the address needed for this purpose. Keep the public identity lookup unchanged and serve the new lookup without a public gateway route. Missing or ineligible recipients are skipped. Timeouts and temporary unavailability defer the email within the reminder window. Neither outcome blocks the in-app reminder or core user flows. [Auth data ownership](../../codebase/DATA.md#postgresql) · [Existing public identity contract](../../../proto/auth/v1/user_internal.proto)

[ADR-0007](0007-service-boundaries-and-data-ownership.md#3-dependency-map) is still `Proposed`. Its dependency map does not yet include the Notification-to-Auth recipient lookup. Review this background-only dependency with the service owners as part of the architecture decision. M1-10 will specify and classify the internal contract and implement the authorization checks.

### Send outcomes and duplicate prevention

Notification records one durable email delivery per triggering event ID, recipient user ID and channel. It commits an exclusive claim before attempting SMTP, so redelivery, worker concurrency and restarts share the same delivery history. Persist only delivery state, timing and sanitized error categories. Keep the deduplication record for as long as the triggering event can be redelivered or replayed.

| Outcome | Action |
|---|---|
| Positive final reply after SMTP `DATA` | Record relay acceptance. A later connection-close or `QUIT` error does not change that outcome. |
| Confirmed transient failure before acceptance, such as a valid SMTP 4xx rejection | Retry with backoff, within a bounded attempt budget and before contest start. Resolve the recipient again before a permitted retry. Record failure when the budget is exhausted. |
| Permanent rejection, missing eligible recipient, or expired reminder | Close the delivery without retry. Record the reason category. |
| Acceptance is uncertain, including a lost final reply or an interrupted claim without durable proof of non-acceptance | Record an indeterminate outcome and surface it for investigation. Do not automatically resend, including when a claim expires or the event is redelivered. |

Stop starting new attempts at contest start and cap each send by the remaining time. The SMTP final reply is evidence of relay handoff. Final delivery to a mailbox and relay-side duplicates are outside the application's control. Choosing to suppress an uncertain retry can miss a reminder, including after a crash, while the in-app reminder remains available. This is the proposed trade-off for NFR-R04 at the application boundary. If the team requires safe automatic retry after uncertainty, or the relay fails quota or deliverability checks, revisit the choice using a provider whose idempotency window covers the full recovery window. [SMTP replies after DATA](https://www.rfc-editor.org/rfc/rfc5321.html#section-4.2.5) · [SMTP duplicate risk](https://www.rfc-editor.org/rfc/rfc5321.html#section-6.1)

## Verification for M1-10

| Check | Evidence required |
|---|---|
| Preserve Auth mail | Regression coverage for verification and reset, including template links and release TLS validation. Use a local SMTP fixture or MailHog. |
| Authorize recipient lookup | Notification's approved identity can retrieve the current eligible address. An untrusted caller, or a request for a missing, unverified or suspended recipient, receives no address. Verify the address is absent from events, stored delivery records and telemetry. |
| Deliver a valid reminder | A synthetic M2-01 reminder produces the in-app notification and exactly one accepted email in the local fixture. Confirm the sender and recipient with synthetic data. |
| Recover from redelivery and contention | Replay the same event and run concurrent workers. Restart with an accepted record and with a stale in-progress record. Prove the relay sees at most one accepted send per delivery and the uncertain record is visible. |
| Handle SMTP outcomes | Inject a temporary rejection, permanent rejection, accepted `DATA` followed by failed `QUIT`, and a dropped final `DATA` reply. Prove bounded retries only for known transient non-acceptance. Verify the cutoff at contest start. |
| Isolate failures | Make Auth lookup or the relay unavailable. Verify the in-app reminder still appears, other core journeys continue, and retry and failure counters contain no personal data. |
| Verify managed readiness | Before enabling managed email, verify service identity, sender authentication, egress and quota with the deployment owner. Exercise the expected reminder burst with controlled recipients and record relay handoff and mailbox receipt separately. |

## Consequences

M1-10 owns the SMTP extraction, internal lookup contract, email delivery state and tests. M2-01 owns the reminder event producer and schedule. This ADR records the design only. It does not select an external vendor, provision any resource, change contracts or alter the deployment. ADR review must confirm the recipient-lookup boundary and the missed-reminder trade-off before implementation.
