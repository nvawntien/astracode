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

M1-10 consumes the corrected M1-06 contract only after Gate 1 approval. Exact dependency:
`a7743a5890d01892a3545b0502ff5743448e1ff8` in existing draft PR #88. It adds logical reminder identity,
schedule revision and validity window: `user_id`, `contest_id`, `starts_at`, `reminder_id`,
`schedule_revision`, `remind_at` and `expires_at`. Fact ID survives redelivery; durable uniqueness at
Contest covers contest + schedule revision + user + 30-minute reminder kind. Notification must deduplicate
logical delivery as well as the fact so different scheduler IDs cannot cause a second effect.
[M1-06 corrected semantic handoff](https://github.com/nvawntien/astracode/blob/a7743a5890d01892a3545b0502ff5743448e1ff8/docs/architecture/contracts/events/semantics.md#reminders-and-rescheduling-g1-03) · [corrected schema](https://github.com/nvawntien/astracode/blob/a7743a5890d01892a3545b0502ff5743448e1ff8/docs/architecture/contracts/events/astracode.contest.starting-soon.v1.json)

### Schedule validity gate

The 30-minute trigger is `starts_at - 30 minutes`; expiry is contest start. Redelivery/retry never extends it.
A reschedule to an earlier or later start creates a new durable schedule revision. Pending old-revision
in-app/email work becomes obsolete; no new external attempt may start using that snapshot. Exclusively claimed
work must establish current validity immediately before starting SMTP, under a reviewed race-safe protocol.
A claim alone is not schedule authorization. Work already handed to the relay cannot be recalled; accepted
or indeterminate delivery history must remain, not be reset for a new schedule.
New schedule reminders have new logical identities; a retry/redelivery of the same schedule does not.

Corrected M1-06 explicitly leaves two choices for Orchestrator review: restricted background-only Notification → Contest validity
authorization with a reviewed race-safe protocol, or a Contest-owned authorization/projection protocol with evidence closing the reschedule/send race.
ADR-0007 does not currently authorize Notification → Contest RPC. An eventually consistent projection alone
cannot prove current validity. This ADR selects neither mechanism and adds no dependency. If validity cannot
be established, defer within the window or close as ineligible; do not send using stale data.
Late registration after the normal trigger and a reschedule into the final 30 minutes also require explicit
product review (cutoff-only recipients versus catch-up before start). Neither policy is approved or implemented.
Round 2 review recommends the restricted authorization option and catch-up reminders for eligible late
registrants before start; these remain recommendations, not approvals. Any new Notification → Contest
dependency requires a supplemental architectural decision; accepted ADR-0007 stays unchanged. The protocol
must define a durable authorization linearization point serialized with schedule/eligibility changes, binding
reminder, schedule revision, recipient, channel, expiry and permitted attempt. A bare read RPC or token expiry
alone cannot fence a paused sender. Review must settle whether reschedule waits for, safely revokes unstarted,
or recognizes irrevocably authorized handoff, with recovery for uncertain replies and stale workers. SMTP
acceptance cannot be atomic with Contest scheduling and cannot be recalled. The corrected M1-06 semantic
handoff records alternatives and limitations; none is implemented or approved by this pin refresh.
Managed reminder delivery remains disabled until M2-01/M1-10 have reviewed validity and eligibility contracts.
On every allowed retry, recheck schedule/recipient eligibility and the earliest deadline; start no send at/after
contest start. Claimed work invalidated before SMTP is cancelled without sending; SMTP already begun uses the
acceptance/uncertainty rules below, never an automatic cancel-and-resend. In-app delivery is independent from
SMTP uncertainty but still obeys its own reviewed schedule-validity policy.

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

Notification records durable delivery history per logical reminder, recipient and channel, linked to the
triggering source/fact ID. Durable uniqueness covers both logical identity and event effect. Keep delivery
history for the full replay/redelivery lifetime; do not reset accepted/indeterminate work after expiry.
Persist only timing, identities, state and sanitized categories; never recipient addresses or message bodies.

| State/evidence | Required architectural behavior |
|---|---|
| Pending | No attempt started; still requires eligibility, schedule validity and budget checks. |
| Exclusively claimed | Commit exclusive ownership before SMTP. Only the current fenced owner may start an attempt or update its result. Claim ownership alone is not evidence of acceptance or non-acceptance. |
| Known not accepted, transient | Positive evidence SMTP did not accept, such as an applicable final 4xx rejection, permits bounded retry while eligible. A timeout after DATA does not qualify. |
| Known not accepted, permanent | An applicable definitive permanent rejection closes the delivery; no automatic retry. |
| Relay accepted | Positive final DATA response; record accepted even if QUIT fails. No application resend. This is handoff, not mailbox receipt. |
| Indeterminate | Lost final DATA response, crash after acceptance before durable update, or interrupted started attempt without durable non-acceptance evidence: visible investigation state, automatic resend prohibited. |
| Expired or ineligible | Close unstarted work, including obsolete schedules/recipients; no retry. Preserve accepted/indeterminate evidence if an external attempt already occurred. |

M1-10 must fence ownership before beginning network work, prevent a stale worker from starting another SMTP
attempt or changing a newer owner's state, and prevent concurrent takeover while the previous external attempt
may still run. Lease expiry is not proof that the old sender stopped. Cancellation/connection closure and
bounded cleanup must complete before safe ownership reuse; if it cannot be proven, suppress takeover sending
and record uncertainty. A database fence alone cannot revoke an SMTP handoff already in progress.

Commit durable intent that an external attempt may begin before issuing SMTP. Restart recovery may reclaim
unstarted work only with durable evidence that no send could have begun; any started/possibly started abandoned
attempt without definitive evidence is indeterminate. Safe retry requires recorded non-acceptance, a fresh
exclusive claim, current schedule/recipient eligibility and remaining deadline/budget. Neither generic errors,
claim expiry nor missing accepted status justify retry. Crash after accepted DATA but before status persistence
must not cause automatic resend. A late worker result cannot overwrite the new state; if it provides evidence,
M1-10 must reconcile that evidence under the current owner without issuing another send. Detailed schema,
claim tokens, worker state machine and recovery protocol remain M1-10 work, with fault-injection evidence.

Bound concurrency, timeout and retry budgets for both Auth lookup and SMTP. Start no new attempt
at or after contest start. Bound each send by the earliest of the caller deadline, the SMTP timeout
for the attempt and the reminder cutoff. The SMTP final reply is evidence of relay handoff. Final delivery to a mailbox and relay-side duplicates are outside the application's control. Choosing to suppress an uncertain retry can miss a reminder, including after a crash, while the in-app reminder remains available. This is the proposed trade-off for NFR-R04 at the application boundary. If the team requires safe automatic retry after uncertainty, or the relay fails quota or deliverability checks, revisit the choice using a provider whose idempotency window covers the full recovery window. [SMTP replies after DATA](https://www.rfc-editor.org/rfc/rfc5321.html#section-4.2.5) · [SMTP duplicate risk](https://www.rfc-editor.org/rfc/rfc5321.html#section-6.1)

### Shared relay capacity and Auth isolation

Separate sender credentials do not establish separate provider quotas. Managed Notification email remains
**disabled** until Notification, Auth and deployment owners review measured capacity/isolation evidence:

- Notification-specific concurrency cap, token/rate limit, bounded queue/attempt time, retry count and total retry budget; cancellation stops network work and releases slots only after cleanup.
- Explicit relay quota allocation and reserved capacity for Auth verification/reset, including shared account, connection, rate and daily limits. Notification bursts/retries must not consume the Auth reserve.
- Controlled-recipient burst tests at the expected contest load, including throttling/outage, demonstrate bounded Notification queues and Auth latency/success. Record relay acceptance separately from mailbox delivery; no production recipients or production sending authorized.
- Sender authentication, verified TLS certificates, approved egress, runtime secret injection and scoped service identities for each service; never infer these from Auth's existing readiness.
- Sanitized bounded metrics for state/backlog/age/retries/quota/uncertainty, no addresses, bodies or SMTP raw errors. Alert on quota exhaustion and suppressed uncertain deliveries.
- Independent workers, limits and failure handling keep Notification relay/lookup failure away from in-app delivery, Auth mail, sign-in and core journeys. No shared unbounded worker pool or retry storm.

No provider/vendor selection, resource provisioning, production email or deployment is authorized by this ADR.

## Verification for M1-10

| Check | Evidence required |
|---|---|
| Preserve Auth mail | Regression coverage for verification and reset, including template links and release TLS validation. Use a local SMTP fixture or MailHog. |
| Authorize recipient lookup | Notification's approved identity can retrieve the current eligible address. An untrusted caller, or a request for a missing, unverified or suspended recipient, receives no address. Verify the address is absent from events, stored delivery records and telemetry. |
| Deliver a valid reminder | An M1-06 reminder fixture produces the in-app notification and exactly one accepted email in the local fixture. Confirm the sender and recipient with synthetic data. |
| Recover from redelivery and contention | Replay the same event and run concurrent workers. Restart with an accepted record and with a stale in-progress record. Prove the application never initiates a duplicate after accepted/indeterminate history; relay-side duplicates are outside its control. Exercise claim expiry while an old sender is paused before network work, restart after intent, stale result writes and crash after DATA acceptance. The uncertain record remains visible. |
| Handle SMTP outcomes | Inject a temporary rejection, permanent rejection, accepted `DATA` followed by failed `QUIT`, and a dropped final `DATA` reply. Prove bounded retries only for known transient non-acceptance. Verify that each of the caller deadline, SMTP timeout and reminder cutoff can be the limiting deadline. |
| Isolate failures | Make Auth lookup or the relay unavailable. Verify the in-app reminder still appears, other core journeys continue, and retry and failure counters contain no personal data. |
| Verify managed readiness | With the deployment owner, verify Notification runtime secret delivery, scoped identity and access, sender authentication, egress and quota. Exercise the expected reminder burst with controlled recipients. If relay quota is shared, verify the burst leaves capacity for Auth verification and reset. Record relay handoff and mailbox receipt separately. |

## Review before acceptance

Explicit Orchestrator acceptance is required. Status remains Proposed. The lead and service owners still need to review the proposed SMTP transport and the trade-off of
potentially missing a reminder when acceptance is indeterminate. The background recipient lookup
follows the accepted dependency and security boundary in ADR-0007.

## Remediation review evidence

[Commands, results and limitations](0009-review-evidence.md).

M1-11-01: strengthened ownership/recovery and acceptance distinctions; SMTP duplicate-suppression versus missed
reminder trade-off remains Proposed, requiring explicit Orchestrator approval. M1-11-02: exact M1-06 dependency
above; validity and late-registration blockers retained. M1-11-03: capacity/Auth isolation gate strengthened;
managed sending remains disabled pending evidence. No runtime implementation is claimed.

Inspected Auth `smtp_provider.go`: `DialContext` plus socket deadline uses configured SMTP timeout; after dial,
caller cancellation is not separately wired to close the connection, and the socket deadline does not take the
minimum with caller deadline. The adapter supports TLS/STARTTLS with ServerName and TLS 1.2 minimum; release
config requires authenticated encrypted transport. It writes DATA, calls `w.Close()` (final reply) then returns
`client.Quit()`. It returns generic errors, with no durable state/claim or uncertainty classification.
M1-10 cannot extract this verbatim as a durable sender. Preserve verification/reset links, templates and send
policy with regression tests, and prove bounded deadline/cancellation behavior plus DATA/QUIT uncertainty using
local fixtures. Existing source tests do not prove these new obligations. Auth and Notification retain separate
business policy, credentials and delivery ownership; no new email microservice.

Accepted ADR-0005 and ADR-0007 at develop `a395294d89933c96354ab38512609b1d08178a39` were verified via
committed objects; no accepted ADR was edited. M1-06 is still a draft and Gate 1 is open; dependency pin is
review evidence, not a claim of approved or deployed validity behavior.

## Consequences

M1-10 owns the SMTP extraction, internal lookup contract, email delivery state and tests. M2-01 owns the reminder event producer and schedule. This ADR records the design only. It does not select an external vendor, provision any resource, change contracts or alter the deployment.
