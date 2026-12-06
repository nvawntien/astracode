## ADDED Requirements

### Requirement: Recoverable durable judging publication
The system SHALL retain every committed initial or Rejudge publication obligation through delivery outages,
restart and migration. It SHALL preserve the Submission/Attempt atomicity and publish the persisted judge request
without changing its Submission key, Attempt identity or business payload. Exhausted legacy obligations SHALL
remain explicitly visible and recoverable; migration SHALL neither silently delete them nor republish completed work.

#### Scenario: Creation or Rejudge rolls back
- **WHEN** persistence of a Submission change, Attempt or required publication fails
- **THEN** none of those changes commits and no corresponding judging request is delivered

#### Scenario: Legacy backlog migration
- **WHEN** migration encounters pending, exhausted and previously published judge requests
- **THEN** all retain stable identities and business data, exhausted work is visibly recoverable, and previously published work is not automatically sent again

### Requirement: Judge diagnostics and result fences survive relay extraction
The system SHALL preserve the established legacy judge diagnostic correlation handling independently of business
validation. Missing or unusable diagnostic correlation SHALL not corrupt otherwise valid work. Diagnostic Attempt
fallback SHALL not prove originating request identity or replace current-Attempt result fencing.

#### Scenario: Mixed legacy diagnostic payloads
- **WHEN** old or new judge requests contain absent, duplicate, wrong-type or otherwise unusable optional diagnostic metadata
- **THEN** delivery preserves the original stored bytes and the established diagnostic fallback behavior without altering Attempt identity

#### Scenario: Redelivery after Rejudge
- **WHEN** relay recovery duplicates an old-Attempt request or its result after another Attempt becomes current
- **THEN** existing result validation and stale/duplicate-result rejection remain in force with no overwritten current result
