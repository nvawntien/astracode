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


### Requirement: Contest participation admission

Contest SHALL admit only registered participants and selected DSA problems using trusted primary time in the half-open interval from confirmed start through exclusive end. Admission SHALL bind a stable operation identity and the existing numeric Problem/Submission identifiers. Submission SHALL preserve its atomic submission, attempt and outbox path and durable admission association. Practice submissions SHALL remain independent of Contest availability.

#### Scenario: Lost admission response and closure
- **WHEN** the same complete operation binding is retried after its successful admission or after the contest closes
- **THEN** Contest recovers the immutable original evidence; a conflicting binding fails closed and no second logical submission is created.

### Requirement: Deterministic live standings

Contest SHALL rank participants by solved count descending and penalty ascending without a freeze. Equal scores SHALL share competition rank. Each solved problem SHALL contribute elapsed whole minutes at the first accepted submission's trusted admission time and five minutes per preceding Wrong Answer, Time Limit, Memory Limit, Runtime Error or Output Limit submission. Compilation and System errors and unsolved problems SHALL add no penalty. Existing numeric problem/submission IDs SHALL be preserved.

#### Scenario: Ties and order-independent replay
- **WHEN** participants have equal solved counts and total penalties or authoritative submissions arrive out of order
- **THEN** tied participants share rank, subsequent ranks skip tied places, and replaying the same current submission states produces the same standings.

### Requirement: Attempt-aware reconciled completion

Contest SHALL replace a submission's projection only with applicable authoritative attempt state. Duplicate or stale evidence SHALL NOT add solves or penalties. Conflicting same-revision evidence SHALL fail closed. Standings finalization SHALL wait for authoritative reconciliation of all admitted operations, commits and applicable attempts; Notification and rating availability SHALL NOT prevent independently completed Contest functionality.

#### Scenario: Late verdict or unresolved commit
- **WHEN** an admitted submission receives its verdict after closure or its commit remains unresolved
- **THEN** the late verdict remains eligible for projection and unresolved work keeps finalization pending; closure alone does not emit standings or rating completion.

### Requirement: Complete Contest user journey

Contest SHALL support authorized contest management, confirmed DSA selection and scheduling, list/detail, registration, participation and results through the existing service boundaries. The frontend SHALL present actual service state and pending completion without representing disabled integrations as complete.

#### Scenario: Notification dependency unavailable
- **WHEN** Contest management and participation dependencies are ready but reminder delivery is not
- **THEN** independent Contest functionality remains usable and reminder execution remains disabled.

### Requirement: Whole-manifest Submission finalization cutoff
Standings finalization SHALL use one durable owning observation of the complete closed admitted set with immutable identity and cutoff. The same request SHALL reject changed membership or admission evidence and recover the original completed snapshot. Unknown, unfinished or nonterminal operations SHALL remain pending. Later rejudges SHALL NOT silently rewrite that snapshot or freeze normal judging; Contest SHALL retain resulting differences as explicit correction work.

#### Scenario: More than one retrieval chunk
- **WHEN** a closed admitted set requires multiple bounded reads
- **THEN** all rows come from the same owning observation and independent batch evidence cannot authorize finality

#### Scenario: Pending and retry
- **WHEN** any admitted operation is unknown, unfinished or nonterminal
- **THEN** no completed snapshot is returned and the same request can retry without changing its manifest

#### Scenario: Completed replay after rejudge
- **WHEN** the same completed request is repeated after a newer applicable attempt
- **THEN** the original snapshot identity, cutoff and rows are returned and newer facts remain separate correction work

#### Scenario: Empty closed manifest
- **WHEN** the complete closed admitted set is empty
- **THEN** finality still requires one durable owning snapshot for that empty set

### Requirement: Authorized Contest statement and submission
Registered verified participants SHALL receive only safe owning statements after authoritative access begins, bound to current confirmed Contest reservation and membership. Before-start, stale/foreign/deleted/non-DSA and unavailable authority SHALL deny access; ordinary practice visibility SHALL remain unchanged. Registered participant read-only access SHALL persist from starts_at inclusive without automatic expiry, including after end, with fresh current Auth and Problem restrictions on every read. New submissions SHALL retain the exclusive ends_at boundary; statement access SHALL NOT authorize hidden-problem practice.
#### Scenario: Contest submission retry
- **WHEN** a verified participant repeats the identical canonical Contest operation and payload
- **THEN** the original numeric Submission and Attempt identity are recovered without duplicate judging, while changed binding or partial/invalid Contest fields fail without practice fallback
#### Scenario: Statement privacy
- **WHEN** a registered participant obtains an authorized statement
- **THEN** only the safe public statement fields and public examples are returned, without official testcase data, private storage, reference source or reservation credentials

### Requirement: Official Contest judging priority
Verified admitted official Contest submissions SHALL receive preferential dispatch over ordinary practice during competition workload, using durable authoritative classification and existing transactional Outbox/Worker execution. Normal jobs SHALL make bounded progress; otherwise idle capacity SHALL be borrowable and reclaimed only as running jobs complete. Shared RunCode SHALL NOT exhaust reserved Contest execution capacity. Total executor/sandbox limits SHALL remain enforced.
#### Scenario: Mixed backlog
- **WHEN** Normal backlog saturates execution and verified Contest jobs arrive
- **THEN** available capacity preferentially dispatches Contest work while Normal retains bounded progress without preemption
#### Scenario: Trusted durable classification
- **WHEN** an admitted original Contest attempt is retried or remains outstanding after end
- **THEN** its persisted lane and original identity remain, while forged browser priority cannot promote a job
#### Scenario: Runtime acceptance
- **WHEN** the integrated scheduler is evaluated under the same mixed workload
- **THEN** Contest and Practice queue wait p50/p95/p99, recovery/rebalance and shared resource bounds are measured before priority acceptance is claimed
