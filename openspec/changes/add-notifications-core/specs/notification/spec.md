## ADDED Requirements

### Requirement: NC-01 Owned durable notification effects

The system SHALL durably create at most one owned in-app effect per supported triggering fact and recipient, preserving fact identity across version changes, replay and recovery. Logical reminder uniqueness SHALL additionally cover contest, schedule revision, recipient, reminder kind and channel. Notification SHALL retain only identifiers, controlled categories and safe timing/count metadata, excluding personal addresses, comments, diagnostics and premium content.

#### Scenario: Duplicate fact or version replay
- **WHEN** a fact is redelivered or represented in another selected supported version
- **THEN** the existing effect is returned without another item or unread increment

#### Scenario: Different fact ID aliases one reminder
- **WHEN** normal/catch-up scheduling or replay supplies the same logical reminder tuple
- **THEN** each channel retains one logical delivery and existing execution history

#### Scenario: Conflicting fact or binding
- **WHEN** a known fact or reminder alias conflicts with its persisted known meaning
- **THEN** the conflict has no new business effect and is surfaced for owning reconciliation

### Requirement: NC-02 Authenticated inbox and monotonic read state

The system SHALL let an authenticated user list only their own eligible notifications and read a coherent unread count. Items SHALL be ordered newest first with deterministic tie breaking and bounded pagination. Marking an item read SHALL be monotonic and idempotent, preserving the first read time. Staff SHALL have no other-user inbox override. Digest visibility SHALL require review-capable authorization.

#### Scenario: Owned history and empty state
- **WHEN** an authenticated user lists an owned inbox or requests its unread count
- **THEN** the system returns a bounded safe page or empty result and the matching authoritative count/version

#### Scenario: Concurrent read retries
- **WHEN** two requests mark the same owned unread item read
- **THEN** only one transition changes unread state and both recover the same first read time

#### Scenario: Anonymous foreign or invalid input
- **WHEN** a request lacks valid identity, targets another owner even as staff, or supplies invalid pagination/read input
- **THEN** it reveals no foreign data and applies no change; missing/foreign/invisible items share a not-found outcome

### Requirement: NC-03 Private moderation outcomes

The system SHALL create author in-app notifications for Problem/Quiz approval, requested changes, rejection and failed pre-check facts. Notifications SHALL preserve content/review/decision identity and controlled categories. The authenticated frontend SHALL retrieve reason/comment from Problem under current author/staff authorization and historical visibility; Notification SHALL neither retain those details nor fetch them through a private detail dependency.

#### Scenario: Author decisions and failed pre-check
- **WHEN** a supported author outcome or failed pre-check commits at its owner
- **THEN** the author receives one safe reference notice, including the controlled rejection category where required

#### Scenario: Nonfailed pre-check
- **WHEN** a pre-check is passed or has system-error outcome
- **THEN** it does not create an author failure notification

#### Scenario: Details denied or unavailable
- **WHEN** a notification is opened but the authoritative detail read is forbidden or unavailable
- **THEN** no details are disclosed from notification storage and the existing inbox notice remains with a safe unavailable state

### Requirement: NC-04 Daily authoritative moderator digest

The system SHALL trigger a count-only digest once daily at 09:00 Asia/Ho_Chi_Minh for active review-capable recipients when authoritative Problem/Quiz waiting counts are nonzero. One daily recipient effect SHALL survive repeated/concurrent scheduling and restart. As a PROPOSED policy requiring Gate 1 approval, new same-day effect attempts SHALL NOT start at/after 09:15 and no historical daily backlog SHALL be sent. Missing source evidence SHALL not be interpreted as zero.

#### Scenario: Nonzero due batch
- **WHEN** the daily trigger has a successful authoritative count and completed eligible recipient snapshot
- **THEN** one count-only digest is created per recipient using that frozen daily evidence

#### Scenario: Zero or unavailable source
- **WHEN** counts are zero or the counts/directory source is unavailable
- **THEN** zero produces no notice; unavailable work defers within the approved window without invented counts or a falsely completed batch

#### Scenario: Partial fanout replay and cutoff
- **WHEN** a batch restarts after some recipients committed or reaches its approved cutoff
- **THEN** committed effects recover without duplicates and no new effect starts at/after cutoff or for an older daily backlog

### Requirement: NC-05 Independent durable email outcomes

The system SHALL persist independent in-app and email histories. Email retries SHALL require reliable durable transient non-acceptance, remaining eligibility/budgets and a fresh permitted attempt. Relay acceptance and indeterminate acceptance SHALL prohibit automatic resend. Lost acceptance evidence, stale workers and restart SHALL not create a duplicate external attempt. Relay handoff SHALL not imply mailbox receipt.

#### Scenario: Accepted DATA with cleanup failure
- **WHEN** the relay accepts DATA and QUIT fails
- **THEN** the delivery remains relay accepted and no automatic resend occurs

#### Scenario: Lost final reply or abandoned launch
- **WHEN** final DATA acceptance is uncertain or a possibly started attempt has no conclusive persisted outcome
- **THEN** email becomes visibly indeterminate with no automatic resend, while in-app recovery remains independent

#### Scenario: Known transient versus permanent non-acceptance
- **WHEN** durable evidence establishes a transient or permanent non-acceptance
- **THEN** only transient evidence can lead to a bounded fresh attempt after all current checks; permanent evidence closes it

### Requirement: NC-06 Shared transport and Auth isolation

The system SHALL reuse a generic bounded SMTP transport with independent Auth and Notification adapters, credentials, templates and policies. Auth verification/reset behavior SHALL be preserved. Ownership fencing, cancellation, connection closure and cleanup SHALL prevent a stale sender from starting another attempt; a lease alone SHALL not be treated as physical fencing.

#### Scenario: Auth regression
- **WHEN** the shared transport replaces Auth protocol mechanics
- **THEN** verification/reset links, template behavior, release TLS checks and existing public outcomes retain reviewed regression behavior

#### Scenario: Paused sender and claim loss
- **WHEN** an email worker pauses before/after launch or loses ownership
- **THEN** no stale or replacement sender starts an extra attempt and incomplete cleanup retains uncertainty/capacity rather than permitting takeover

#### Scenario: Sensitive lookup or transport error
- **WHEN** lookup/SMTP failure includes private address or message information
- **THEN** only sanitized bounded categories enter storage or telemetry and no address/body is persisted

### Requirement: NC-07 Restricted current recipient lookup

The system SHALL resolve the current eligible email recipient from Auth only on the background delivery path using encrypted certificate-verified authenticated service identity and method authorization. Only active, verified, nonsuspended recipients SHALL yield a transient delivery address. Missing/ineligible recipients SHALL be indistinguishable and skipped; temporary unavailability SHALL defer within bounds, independently of in-app effects.

#### Scenario: Eligible current recipient
- **WHEN** an authorized background sender resolves an eligible recipient immediately before a permitted attempt
- **THEN** the current address is used in memory only and is resolved afresh for any safe retry

#### Scenario: Untrusted caller or ineligible account
- **WHEN** an unauthorized service requests a lookup or the recipient is missing/inactive/unverified/suspended
- **THEN** no address is disclosed and no email is started

#### Scenario: Lookup outage
- **WHEN** Auth lookup times out or is unavailable
- **THEN** bounded deferred email work does not suppress in-app delivery or core journeys

### Requirement: NC-08 Contest-authorized channel execution

The system SHALL follow Accepted durable per-attempt Contest authorization, immutable binding/deadlines and exclusive channel outcomes. Uncertain authorization SHALL recover the same attempt; temporary no-grant deferral SHALL not permit replacement. Only terminal no-grant evidence or legal predecessor outcomes SHALL permit a new otherwise eligible attempt. An authorized old revision SHALL retain only its original bounded window. New in-app effects SHALL commit strictly before the applicable cutoff; unresolved local transactions SHALL recover authoritatively rather than acquire SMTP uncertainty semantics.

#### Scenario: Uncertain deferral and replacement
- **WHEN** a response is lost, a predecessor remains unresolved or an old assessment arrives
- **THEN** same-attempt fenced recovery preserves newer evidence and no replacement executes without authoritative closure

#### Scenario: Reschedule order
- **WHEN** rescheduling commits before a new old-revision authorization or after an existing grant
- **THEN** the former denies new old-revision execution; the latter permits only the originally bound fenced attempt within its immutable window

#### Scenario: Local commit recovery and exclusive cutoff
- **WHEN** an in-app transaction response is lost or lock/commit crosses its cutoff
- **THEN** committed evidence is recovered once, unresolved work remains recovering, and no new effect may commit at/after cutoff

#### Scenario: Channel outcome mismatch
- **WHEN** an email-only outcome is reported for in-app or a local-effect outcome for email
- **THEN** the outcome changes no authorization state and opens no retry slot

### Requirement: NC-09 Bounded readiness and failure isolation

The system SHALL bound worker concurrency, retries, calls, queues and operations, emit sanitized bounded state/lag/age/uncertainty metrics, and keep managed email disabled until owner-reviewed validity, security, quota, reserved Auth capacity and isolation evidence passes. Synthetic fixtures SHALL not be represented as runtime or managed acceptance. Missing physical/deadline proof SHALL keep affected channel execution disabled.

#### Scenario: Managed readiness absent
- **WHEN** capacity, service identity, sender authentication, deadline/fencing or owner evidence is absent
- **THEN** managed email and any unproven execution remain disabled without blocking independent core journeys

#### Scenario: Notification outage and relay burst
- **WHEN** Notification, Auth lookup or SMTP fails or throttles
- **THEN** bounded independent delivery handling preserves in-app/core availability and reserved Auth verification/reset capacity

#### Scenario: Retry exhaustion and replay
- **WHEN** a bounded budget is exhausted and the broker/controller restarts
- **THEN** visible durable state and effect history survive; neither restart nor replay resets the budget or authorizes an uncertain resend
