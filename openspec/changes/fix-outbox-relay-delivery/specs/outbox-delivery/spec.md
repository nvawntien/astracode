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

### Requirement: Validated stable ordering mapping
The system SHALL resolve aggregate, destination, key and ordering lane through a stable reviewed mapping. It SHALL reject conflicting metadata, duplicate same-fact destination/lane obligations and lane changes that evade unresolved work.

#### Scenario: Conflicting or undeclared lane
- **WHEN** a producer supplies an undeclared lane or conflicting aggregate/key metadata
- **THEN** the entire owning transaction is rejected without publication

#### Scenario: Same sequence collision
- **WHEN** multiple outputs for one fact resolve to the same destination and lane
- **THEN** the conflicting set is rejected atomically rather than ordered by incidental allocation

#### Scenario: Concurrent mapping evolution
- **WHEN** old and new incompatible mappings compete while earlier work is unfinished
- **THEN** only the reviewed fenced mapping can enqueue and unresolved earlier work cannot be bypassed

### Requirement: Capacity and fresh ownership before send
The system SHALL claim only work fitting reserved bounded execution capacity, validate unexpired ownership using fresh database time after lock acquisition before send, and terminate transport work within a supervised bound without accumulating workers.

#### Scenario: Saturated execution capacity
- **WHEN** all sender slots are occupied and at least 100 eligible candidates exist
- **THEN** no additional work is claimed or queued behind those senders

#### Scenario: Expired before send
- **WHEN** claimed work waits or loses its lease before execution preflight
- **THEN** no send starts and no send count increases

#### Scenario: Expiry during database lock wait
- **WHEN** a claim mutation waits for a lock until after expiry
- **THEN** fresh post-lock database time rejects the expired owner even if its transaction began earlier

#### Scenario: Hung transport and shutdown
- **WHEN** a transport call or close never returns and shutdown or deadline occurs
- **THEN** bounded supervision terminates and reaps owned workers before capacity reuse or stops all claims as unhealthy without spawning replacements

### Requirement: Enforced resumable legacy cutover
The system SHALL prevent legacy writes and publishing after a verified cutover boundary, keep new work inactive until complete migration evidence is committed, and resume bounded interrupted migration without losing immutable legacy obligations.

#### Scenario: Old writer survives cutover
- **WHEN** an already-running or restarted legacy process attempts a legacy write or cached publication after freeze
- **THEN** the enforced write and publisher boundaries prevent both and new activation remains blocked without their evidence

#### Scenario: Interrupted migration batch
- **WHEN** migration fails partway through a batch before activation
- **THEN** that batch and its checkpoint roll back together and completed verified batches resume without duplicate identities or overwriting mismatches

#### Scenario: Recovery before and after new writes
- **WHEN** verification fails before activation or an application rollback is requested after new writes
- **THEN** old authority stays excluded and only verified compatible forward recovery proceeds without destructive rollback or reopening legacy writes

### Requirement: Safe remediation classification
The system SHALL reject invalid new publications before commit, schedule repairable dependency/configuration failures for retry and quarantine corrupt persisted obligations. Requeue SHALL NOT repair immutable malformed data or release its ordering barrier.

#### Scenario: Corrupt persisted publication
- **WHEN** an operator attempts requeue of malformed or irreparable persisted bytes
- **THEN** requeue is refused while original evidence, audit, visibility and ordering barrier remain for separately reviewed remediation

#### Scenario: Repairable configuration failure
- **WHEN** a valid immutable publication cannot be sent until authorized configuration is restored
- **THEN** scheduled retry or eligible audited requeue can resume without editing its bytes or resetting history

### Requirement: Distinct delivery observation semantics
The system SHALL distinguish actual invocation observations, durable dispatch reservations, known failed sends, uncertain outcomes and retained legacy failure history. Historical failure thresholds SHALL NOT imply terminal failure or judging completeness.

#### Scenario: Failure threshold versus permanent state
- **WHEN** retrying work exceeds five recorded failures while another corrupt obligation fails before any send
- **THEN** legacy threshold and new failed-state observations remain distinct, no-send failures add no send count, and freshness failures cannot appear as success

### Requirement: Independent bounded scheduling and dispatch outcomes
The system SHALL let each available execution slot progress independently without waiting for a slow sibling or a fixed sleep when successful work leaves eligible backlog. It SHALL require a current unresolved dispatch reservation and valid nonnegative broker coordinates for durable published completion. Undispatched claims SHALL NOT fabricate send outcomes, and unresolved reservations SHALL NOT be erased by release or deferral.

#### Scenario: Busy slot and eligible backlog
- **WHEN** one bounded sender slot stays occupied while another completes publications and more independent heads are eligible
- **THEN** the free slot continues claiming and delivering without a batch barrier or idle poll delay and shutdown still waits for bounded cleanup

#### Scenario: Completion without dispatch or valid acknowledgement
- **WHEN** a claimant completes without current-generation preflight, supplies negative acknowledgement coordinates or uses a stale generation
- **THEN** durable completion is rejected and publication progress remains unchanged

#### Scenario: Unresolved dispatch cannot be released or deferred
- **WHEN** a generation has a dispatch reservation without a durable outcome and a caller attempts release or undispatched deferral
- **THEN** the transition is rejected and the reservation remains available for explicit uncertain outcome or expiry recovery

### Requirement: Durable generation uncertainty and identity-safe cleanup
The system SHALL atomically account uncertainty once when recovering an expired reserved generation without a durable outcome, separately from undispatched claims and confirmed failures. Cleanup SHALL own the child identity through signaling and reaping and SHALL NOT signal recycled identities after reaping starts.

#### Scenario: Expired dispatch counted once
- **WHEN** an acknowledgement write fails or a publisher stops after dispatch and concurrent recovery claims contend after expiry
- **THEN** only one takeover accounts that generation as uncertain and stale or repeated outcomes cannot count it again

#### Scenario: Expired undispatched claim does not imply send
- **WHEN** an undispatched claim expires or a generation already has a durable retry outcome
- **THEN** recovery adds no new uncertainty or known-send failure for that generation

#### Scenario: Child exit before cleanup and recycled identity
- **WHEN** a child exits before IPC processing ends or cleanup is requested repeatedly after reaping
- **THEN** signaling is restricted to the owned unreaped child identity and no recycled PID or unrelated process group receives cleanup signals
