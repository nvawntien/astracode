## ADDED Requirements

### Requirement: CM-32 Bound Community submission eligibility
The system SHALL require current verified account and distinct-accepted threshold evidence bound to the exact author and submitted review inputs before Community admission. Missing, expired, future or inconsistent evidence SHALL remain unavailable. Definitive account/threshold or entitlement failure SHALL deny admission. Existing cross-kind reservation limits SHALL apply without releasing uncertain work.

#### Scenario: Missing authority or expired evidence
- **WHEN** required admission evidence is missing, expired or inconsistent with the submitted revision
- **THEN** admission remains unavailable and creates no reservation

#### Scenario: Threshold and reservation limits
- **WHEN** a verified eligible author meets the five-distinct-Accepted threshold but already has three live cross-kind reservations
- **THEN** a new reservation is refused while identical retained review replay preserves its original reservation

### Requirement: CM-33 Authorized claim and atomic decision orchestration
The system SHALL restrict review claims and decisions to independently authenticated moderation staff with current content access. Mutations SHALL bind the canonical author and exact frozen review inputs. A decision SHALL retain the existing current-claim checks and commit its required moderation publication in the owning transaction. Private reason/comment SHALL remain outside notification publications. Command replay SHALL preserve complete logical input and uncertain commit recovery.

#### Scenario: Foreign input or insufficient access
- **WHEN** a caller lacks staff permission, supplies a changed frozen revision, or cannot access current undeleted content
- **THEN** no review mutation or moderation publication occurs

#### Scenario: Decision and publication succeed or fail together
- **WHEN** a decision is recorded and its required publication succeeds or fails
- **THEN** both commit together or the owning transaction rolls back, preserving only controlled notification references

#### Scenario: Required approval cutover is unavailable
- **WHEN** publication or canonical payload cutover prerequisites are unavailable
- **THEN** approval remains unavailable without a success response or substitute publication
