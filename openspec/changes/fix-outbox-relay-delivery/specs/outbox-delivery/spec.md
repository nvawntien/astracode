## Purpose

Ensure committed publication obligations remain recoverable across publisher failures, concurrent delivery and
broker outages while preserving aggregate order, immutable identity and visible operational failure.

## ADDED Requirements

### Requirement: Atomic independent publication obligations
The system SHALL commit a fact and all its required publication representations atomically with the owning state
change. Distinct facts SHALL not reuse event identity. Each required destination/representation SHALL have its own
stable publication identity and delivery state, independent of the fact's event identity.

#### Scenario: Required representation fails validation
- **WHEN** one of two required representations is invalid or exceeds its applicable encoded size limit
- **THEN** neither the state change nor either publication commits

#### Scenario: Partial dual publication
- **WHEN** one representation is acknowledged and its sibling fails
- **THEN** only the acknowledged publication can complete and the sibling remains independently recoverable with the same event identity

### Requirement: Exclusive recoverable delivery ownership
The system SHALL grant at most one current delivery claim per publication, bound delivery work by deadlines, and
reject state mutations from stale owners. Expired or abandoned claims SHALL become recoverable without changing
publication content or identity. Claiming SHALL not hold business transactions open during broker communication.

#### Scenario: Concurrent publishers and stale completion
- **WHEN** two publishers contend, the first loses ownership and later attempts completion after recovery by the second
- **THEN** only the current owner's state transition succeeds and the stale publisher cannot advance later work

#### Scenario: Publisher stops during delivery
- **WHEN** a publisher stops after claiming but before durable completion
- **THEN** recovery can reclaim the obligation after its bounded ownership expires

### Requirement: Ordered progress without global head-of-line blocking
The system SHALL preserve committed aggregate publication order within each destination/representation stream.
Unresolved earlier work, including failed or uncertain work, SHALL prevent later work in that stream from passing
it. Other independent streams SHALL remain eligible. Duplicate late arrivals SHALL remain possible under at-least-once delivery.

#### Scenario: Delayed head and independent streams
- **WHEN** at least 100 earlier publications are awaiting retry or have failed and later publications exist in their streams and an independent eligible stream
- **THEN** later work in the blocked stream stays blocked while eligible work in the independent stream progresses

#### Scenario: Commit order and version independence
- **WHEN** concurrent state changes create ordered facts with two representations and one earlier representation fails
- **THEN** each representation stream follows the committed aggregate order and its sibling stream can progress independently

### Requirement: Time-based outage recovery
The system SHALL persist retry eligibility using bounded exponential backoff and jitter, and SHALL not consume
retry eligibility on idle polling. Transient broker or persistence outage SHALL not silently exhaust a publication
because a fixed number of polling cycles elapsed. Permanently undeliverable obligations SHALL enter visible failed
state with a recoverable history and SHALL not occupy every eligible batch.

#### Scenario: Extended outage and restart
- **WHEN** the broker remains unavailable beyond five polling cycles and publishers restart
- **THEN** committed work remains retained with scheduled retries and resumes after recovery without a new identity

#### Scenario: Permanent failure
- **WHEN** a publication is deterministically undeliverable
- **THEN** it is visibly failed with a sanitized reason and retains its content and ordering barrier for controlled recovery

### Requirement: Acknowledgement uncertainty and durable effects
The system SHALL treat broker acknowledgement and durable publication completion as separate operations.
Uncertain completion SHALL permit redelivery of the same publication, not creation of another fact. Consumers
used to verify delivery SHALL durably deduplicate effects by their contract's event or Attempt identity.

#### Scenario: Acknowledged delivery loses status write
- **WHEN** the broker acknowledges but the completion write fails and recovery republishes
- **THEN** content, key and identities remain unchanged and the tested durable consumer effect occurs once

### Requirement: Immutable replay and version switching
The system SHALL preserve persisted bytes, destination, key and event identity during retries or controlled replay.
Replay SHALL retain original publication evidence. Consumer version selection and switching SHALL not discard
unprocessed facts or allow sibling representations to apply a second effect. Unsupported versions SHALL not
consume supported-event deduplication history.

#### Scenario: Unsupported version followed by supported version
- **WHEN** a consumer sees an unsupported sibling before its supported representation
- **THEN** the supported representation can still apply its effect once

#### Scenario: Version switch and replay
- **WHEN** a consumer switches selected representation and the original fact is replayed
- **THEN** completed effects remain deduplicated and previously unprocessed facts are still applied once

### Requirement: Failure visibility and controlled recovery
The system SHALL expose fresh or explicitly unavailable bounded observations of outstanding, scheduled, claimed,
failed and blocked work, plus age and sanitized failure categories. Failed work and observation failure SHALL
raise an evaluable alert. Authorized recovery SHALL target explicit publications, preserve identity/content/order,
and retain audit history. Broker payloads and personal data SHALL not appear in diagnostics.

#### Scenario: Observation or delivery fails
- **WHEN** delivery is failed or the owning-state observation becomes unavailable
- **THEN** the corresponding failure or observation alert is visible without presenting stale success or sensitive data

#### Scenario: Recovery competes with publishers
- **WHEN** an authorized operator retries a failed publication while another process owns or has completed it
- **THEN** the stale recovery is rejected and no completed publication is silently reset
