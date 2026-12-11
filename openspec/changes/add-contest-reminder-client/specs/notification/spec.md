## ADDED Requirements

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

#### Scenario: Recover an uncertain outcome report
- **WHEN** a committed channel outcome report response is lost
- **THEN** same-attempt Resolve/report recovers complete immutable binding/grant/outcome evidence without a new execution

#### Scenario: Conflicting native recovery response
- **WHEN** a reply mismatches binding, grant, channel, immutable outcome or revision evidence
- **THEN** it is rejected or reconciled fail-closed and cannot authorize replacement or regress newer state
