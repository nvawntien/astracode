## Purpose

Define the domain event contracts that let Notification and other consumers react to committed AstraCode facts.
This capability covers exchange and compatibility. User-facing delivery is specified separately.

## ADDED Requirements

### Requirement: Versioned notification event contracts

Each event SHALL identify its producer, event type and version, aggregate, occurrence time and event identity.
Each supported type and version SHALL have a declared payload. The event SHALL preserve its known originating
request correlation as a canonical lowercase UUID in 8-4-4-4-12 hexadecimal form. Events without known
originating request correlation SHALL omit it.

#### Scenario: Supported event has its routing metadata
- **WHEN** a producer publishes a fact for a supported event type
- **THEN** a consumer can identify its producer, event version and aggregate and validate the declared payload.

#### Scenario: Scheduled event without a request
- **WHEN** a scheduled reminder originates without a request
- **THEN** the reminder has an event identity and occurrence time and omits request correlation.

#### Scenario: Request origin is unverified
- **WHEN** a submission verdict is committed without verified originating request correlation
- **THEN** the event omits request correlation and preserves separate fact and attempt identities.

### Requirement: Pre-check outcome facts

A pre-check outcome event SHALL identify the content author, content kind, content item, review cycle and outcome.
The event SHALL exclude free-text reasons, diagnostics, email addresses and content.
Analytics SHALL consume the pre-check outcomes. Notification SHALL use a failed pre-check to notify the author.

#### Scenario: Content fails pre-check
- **WHEN** Problem records a failed pre-check and returns a problem or quiz to Draft
- **THEN** Notification can identify the author to notify and the affected content and review cycle.

### Requirement: Moderation outcome facts

A moderation outcome event SHALL refer to the finalized decision and content item and identify the author to notify.
It SHALL distinguish approval, a request for changes and rejection. Rejections SHALL carry a controlled reason
category. The event SHALL exclude free-text review comments.

#### Scenario: Content is rejected
- **WHEN** a moderator commits a rejection of a problem or quiz
- **THEN** the outcome contract identifies the author, content item, decision and rejection category without exposing comments or content.

#### Scenario: Changes are requested
- **WHEN** a moderator commits a request for changes
- **THEN** the outcome contract distinguishes that decision from rejection and identifies the affected author and content item.

### Requirement: Contest reminder facts

A contest reminder event SHALL identify one registered recipient, the contest and the scheduled start time.
A recipient's email address SHALL NOT be included.

#### Scenario: A contest has two reminder recipients
- **WHEN** reminders for two registered participants are recorded for the same scheduled start
- **THEN** each reminder identifies only its own recipient and has a distinct event identity.

### Requirement: Event privacy and size

Producers SHALL publish only contract fields needed for the fact. User information in the event SHALL be limited to
user identifiers. Secrets, source code, official testcase data and premium content SHALL be excluded.
Events SHALL satisfy the contract's serialized size limit.

#### Scenario: Unsafe or oversized data is proposed
- **WHEN** a producer assembles an event containing a prohibited field or exceeding the allowed encoded size
- **THEN** the producer does not publish it.

### Requirement: Redelivery and additive evolution

Redelivery and different representations of one fact SHALL preserve its event identity. Each consumer SHALL
select one supported version per effect, retain processing history across version changes and apply a supported
fact's effect at most once. Consumers SHALL tolerate added optional fields and skip unsupported types or versions
without registering their effects as processed. A malformed event of a supported version SHALL have no
business effect.

#### Scenario: A supported event is redelivered
- **WHEN** a consumer receives the same event again or receives another supported representation of the same fact
- **THEN** the consumer does not apply an already recorded business effect again.

#### Scenario: A sender adds an optional field
- **WHEN** a known event contains its required fields plus a previously unknown optional field
- **THEN** its known data remains usable by an existing consumer.

#### Scenario: A version is unsupported
- **WHEN** an unsupported version arrives before the supported representation of the same fact
- **THEN** the unsupported version has no business effect and does not prevent processing of the supported representation.

#### Scenario: A consumer switches its selected version
- **WHEN** a consumer switches versions after processing one fact and receives its replay plus a previously unprocessed fact
- **THEN** the replay causes no duplicate effect and the previously unprocessed fact takes effect once.

#### Scenario: A required field is invalid
- **WHEN** a supported version arrives with a missing or incorrectly typed required field
- **THEN** the consumer applies no business effect.
