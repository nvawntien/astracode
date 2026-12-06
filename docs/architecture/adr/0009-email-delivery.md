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

**Use a shared SMTP transport for the first Notification email channel.** M1-10 should extract the generic transport from Auth into a package usable by both services. Keep Auth's account templates, token links and send policy in Auth. Notification owns its contest reminder templates and send policy. Both services call the transport from their own adapters and use separately scoped sender credentials. Use MailHog for local tests. Managed Notification sending requires separately approved sender credentials, authenticated TLS with certificate verification, approved egress and a relay quota that fits the expected reminder burst. [Availability and privacy requirements](../../product/nfr.md)

Before enabling managed email, M1-10 and the deployment owner must review how Notification receives
its own SMTP secret at runtime, which service identity it uses and what access that identity needs.
Use the current Azure/k3s runbook for the authority and secret-handling boundaries of existing workloads.
[Azure/k3s lifecycle runbook](../../../infra/azure/lifecycle/README.md#host-configuration-and-authority)

### Recipient resolution

M1-10 consumes the reminder contract after M1-06 clears Gate 1. Draft PR #88 at `692b939` defines
one reminder per registered recipient with `data.user_id`, `data.contest_id` and `data.starts_at`,
and a stable CloudEvents `id`. Use the M1-06 fixtures to verify the integration. M2-01 and M1-10
must agree how to handle pending reminders for the previous start time when a contest is rescheduled.
[M1-06 Draft PR #88](https://github.com/nvawntien/astracode/pull/88) · [Reminder fixtures at `692b939`](https://github.com/nvawntien/astracode/blob/692b939829afabf0bf9dc53f8c6893378d4b3e6c/docs/architecture/contracts/events/examples.json)

Notification resolves the current address just before sending and passes it to the relay in memory.
Under accepted ADR-0005, Kafka carries user IDs and excludes email addresses. Keep the address out
of Notification storage, outbox, caches, logs, traces, metrics and other telemetry. Redact lookup and SMTP
errors, which may contain an address or message data.
[ADR-0005, domain events](https://github.com/nvawntien/astracode/blob/a395294d89933c96354ab38512609b1d08178a39/docs/architecture/adr/0005-api-and-event-conventions.md#3-domain-events)

Accepted ADR-0007 section 3.4 defines the background-only Notification-to-Auth dependency. Auth
returns only the current delivery address for an active, verified, non-suspended account. Use a
separate private RPC by `user_id` with certificate-verified encryption, an authenticated service
identity scoped to Notification and per-method authorization. Keep the public identity lookup unchanged
and serve the new lookup without a public gateway route. M1-10 owns the internal contract, including
its compatibility classification and authorization checks.
Skip missing or ineligible recipients. Defer timeouts and temporary unavailability within the
reminder window. Resolve eligibility and address again before each permitted retry. Lookup or email
failure leaves the in-app reminder and core user flows available.
[ADR-0007 section 3.4](https://github.com/nvawntien/astracode/blob/a395294d89933c96354ab38512609b1d08178a39/docs/architecture/adr/0007-service-boundaries-and-data-ownership.md#34-background-email-recipient-resolution) · [Auth data ownership](../../codebase/DATA.md#postgresql) · [Existing public identity contract](../../../proto/auth/v1/user_internal.proto)

### Send outcomes and duplicate prevention

The shared SMTP transport must distinguish `accepted`, `known-not-accepted` and `indeterminate`.
Auth's adapter currently returns `client.Quit()` after `w.Close()` succeeds. Extracting that function
as-is would expose a cleanup failure after relay acceptance as a send failure. M1-10 must retain
the positive final `DATA` reply as the send outcome even if `QUIT` fails.

Notification records one durable email delivery per triggering event ID, recipient user ID and channel. It commits an exclusive claim before attempting SMTP, so redelivery, worker concurrency and restarts share the same delivery history. Persist only delivery state, timing and sanitized error categories. Keep the deduplication record for as long as the triggering event can be redelivered or replayed.

| Outcome | Action |
|---|---|
| `accepted`: positive final reply after `DATA` | Record relay acceptance even if cleanup fails. |
| `known-not-accepted`: confirmed transient rejection, such as a valid SMTP 4xx | Retry with backoff within the attempt budget and before contest start. Resolve the recipient again. Record failure when the budget is exhausted. |
| `known-not-accepted`: permanent rejection | Close the delivery and record the reason category. |
| `indeterminate`: lost final reply or interrupted claim without durable proof of non-acceptance | Record the outcome for investigation. Suppress automatic resends, including on claim expiry or event redelivery. |
| Missing eligible recipient or expired reminder | Close the delivery and record the reason category. |

Bound concurrency, timeout and retry budgets for both Auth lookup and SMTP. Start no new attempt
at or after contest start. Bound each send by the earliest of the caller deadline, the SMTP timeout
for the attempt and the reminder cutoff. The SMTP final reply is evidence of relay handoff. Final delivery to a mailbox and relay-side duplicates are outside the application's control. Choosing to suppress an uncertain retry can miss a reminder, including after a crash, while the in-app reminder remains available. This is the proposed trade-off for NFR-R04 at the application boundary. If the team requires safe automatic retry after uncertainty, or the relay fails quota or deliverability checks, revisit the choice using a provider whose idempotency window covers the full recovery window. [SMTP replies after DATA](https://www.rfc-editor.org/rfc/rfc5321.html#section-4.2.5) · [SMTP duplicate risk](https://www.rfc-editor.org/rfc/rfc5321.html#section-6.1)

## Verification for M1-10

| Check | Evidence required |
|---|---|
| Preserve Auth mail | Regression coverage for verification and reset, including template links and release TLS validation. Use a local SMTP fixture or MailHog. |
| Authorize recipient lookup | Notification's approved identity can retrieve the current eligible address. An untrusted caller, or a request for a missing, unverified or suspended recipient, receives no address. Verify the address is absent from events, stored delivery records and telemetry. |
| Deliver a valid reminder | An M1-06 reminder fixture produces the in-app notification and exactly one accepted email in the local fixture. Confirm the sender and recipient with synthetic data. |
| Recover from redelivery and contention | Replay the same event and run concurrent workers. Restart with an accepted record and with a stale in-progress record. Prove the relay sees at most one accepted send per delivery and the uncertain record is visible. |
| Handle SMTP outcomes | Inject a temporary rejection, permanent rejection, accepted `DATA` followed by failed `QUIT`, and a dropped final `DATA` reply. Prove bounded retries only for known transient non-acceptance. Verify that each of the caller deadline, SMTP timeout and reminder cutoff can be the limiting deadline. |
| Isolate failures | Make Auth lookup or the relay unavailable. Verify the in-app reminder still appears, other core journeys continue, and retry and failure counters contain no personal data. |
| Verify managed readiness | With the deployment owner, verify Notification runtime secret delivery, scoped identity and access, sender authentication, egress and quota. Exercise the expected reminder burst with controlled recipients. If relay quota is shared, verify the burst leaves capacity for Auth verification and reset. Record relay handoff and mailbox receipt separately. |

## Review before acceptance

The lead and service owners still need to review the proposed SMTP transport and the trade-off of
potentially missing a reminder when acceptance is indeterminate. The background recipient lookup
follows the accepted dependency and security boundary in ADR-0007.

## Consequences

M1-10 owns the SMTP extraction, internal lookup contract, email delivery state and tests. M2-01 owns the reminder event producer and schedule. This ADR records the design only. It does not select an external vendor, provision any resource, change contracts or alter the deployment.
