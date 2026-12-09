## Purpose

Contest owns the confirmed schedule and registration evidence used to schedule reminders and authorize their delivery attempts.

## ADDED Requirements

### Requirement: Authoritative schedule and registration

Contest SHALL preserve stable contest and registration identities, with one registration per contest and participant. Contest SHALL record genuine schedule transitions as immutable increasing revisions and confirm a schedule only after reconciling authoritative Problem reservation evidence. Reminder eligibility SHALL use the confirmed revision and committed Contest registration.

#### Scenario: Reservation remains uncertain
- **WHEN** confirmation evidence is absent, stale or unresolved
- **THEN** Contest does not confirm the proposed revision from that evidence.

#### Scenario: Confirmed reschedule
- **WHEN** a valid reschedule is confirmed
- **THEN** the new revision becomes current atomically and prior revisions retain their original start times.

### Requirement: One reminder obligation per revision and participant

Contest SHALL use one logical reminder per contest, schedule revision, recipient and 30-minute reminder kind. Normal and eligible catch-up processing SHALL share that identity and preserve one reminder identifier and one fact identifier with all required publications committed atomically.

#### Scenario: Normal and catch-up overlap
- **WHEN** normal processing, late registration or reschedule catch-up attempts to record the same eligible obligation at or after its trigger and before its start
- **THEN** a single obligation and fact survive, with the original trigger, exclusive start deadline and actual occurrence time.

#### Scenario: Expired or obsolete revision
- **WHEN** processing reaches the start instant or finds the target revision obsolete
- **THEN** it creates no new obligation for that revision.

#### Scenario: Publication persistence fails
- **WHEN** any required publication cannot be recorded
- **THEN** the corresponding obligation and fact do not commit.

### Requirement: Immutable reminder attempt decisions

Contest SHALL authenticate the caller, bind the complete attempt identity and serialize decisions with schedule, registration, competing channel attempts and predecessor outcomes. Contest SHALL preserve monotonic decision revisions and distinguish durable deferral from terminal no-grant evidence and unknown results.

#### Scenario: Authorization races with reschedule
- **WHEN** an authorization and the authoritative reschedule race
- **THEN** a reschedule that commits first prevents a new grant for the old revision, and a grant that commits first remains recoverable unchanged with exclusive deadline equal to the earlier of authorization time plus 30 seconds and the revision start.

#### Scenario: Authorization races with sealing
- **WHEN** authorization and explicit no-grant sealing race for the same bound attempt
- **THEN** the committed grant or seal persists without replacement, a definitive denial remains immutable, and observation of missing evidence conveys only uncertainty.

#### Scenario: Deferred recovery and binding conflict
- **WHEN** an unconfirmed schedule, temporary eligibility uncertainty or unresolved predecessor prevents granting
- **THEN** Contest records a nonterminal assessment and allows reevaluation of only the same complete binding, subject to current eligibility, deadline and budgets. A changed binding fails closed.

### Requirement: Independent outcome history

Contest SHALL keep separate in-app and email grant and outcome histories, accept only legal channel evidence for the stored grant and preserve outcome revisions independently of decision revisions.

#### Scenario: Lost outcome response
- **WHEN** the identical legal evidence is reported again
- **THEN** Contest returns the same committed outcome, and a conflicting report leaves the committed state intact.

#### Scenario: Competing attempts or uncertain predecessor
- **WHEN** another attempt holds the slot, its outcome is unknown, or its outcome is channel-incompatible or blocks a retry
- **THEN** Contest issues no replacement grant for that channel, and the other channel retains independent eligibility.

### Requirement: Private and bounded authority

Contest SHALL expose reminder evidence only to the authorized Notification workload and SHALL use bounded error categories and evidence identifiers without contact details or delivery content.

#### Scenario: Invalid caller or evidence
- **WHEN** an unauthorized caller or conflicting binding requests evidence
- **THEN** Contest fails closed without disclosing recipient data or internal diagnostics.
