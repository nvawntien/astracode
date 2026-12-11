## Purpose

Provide one consistent premium access decision and simulated membership with exact expiration across supported content tracks.

## ADDED Requirements

### Requirement: Supported track access

The system SHALL grant full entitlement access to DSA content without premium. For Beyond LeetCode, it SHALL grant full entitlement access to Moderators and Admins or to a User whose premium expiry is strictly after the current time. Other callers SHALL receive teaser access. Unknown, malformed and reserved unsupported tracks SHALL deny access for every role. An unsupported nonempty role SHALL deny access. An unauthenticated caller SHALL NOT gain premium access from an expiry value alone. The entitlement decision SHALL NOT replace authentication, ownership, publication, visibility or contest restrictions.

#### Scenario: DSA remains free
- **WHEN** a Guest or supported signed-in role requests DSA content with absent, expired or active premium
- **THEN** the entitlement decision is full and the content's independent visibility rules still apply

#### Scenario: Premium expiry boundary
- **WHEN** a User requests Beyond LeetCode content before the premium expiry
- **THEN** the entitlement decision is full
- **AND** at or after that expiry the decision is teaser, even if the credential is still valid

#### Scenario: Staff access is independent of visibility
- **WHEN** a Moderator or Admin requests a supported premium track without premium
- **THEN** the entitlement decision is full but hidden or reserved content still requires independent authorization

#### Scenario: Missing membership and anonymous claims
- **WHEN** a Guest or a User without premium requests Beyond LeetCode content
- **THEN** only teaser access is available, including when an anonymous input contains an expiry

#### Scenario: Unsupported classifications and roles
- **WHEN** a caller supplies an unsupported track or an unsupported nonempty role
- **THEN** access is denied without a staff bypass or a fallback to DSA

### Requirement: Simulated membership lifecycle

The system SHALL allow an authenticated User to obtain premium through mock checkout and an Admin to grant or revoke another account's premium. A grant SHALL provide a fixed 30-day duration. No real payment SHALL be requested. Only Admins SHALL manage another account's entitlement. Expiration SHALL take effect on each access decision without depending on a background job.

#### Scenario: Checkout and administrative grant
- **WHEN** an authenticated User completes mock checkout or an Admin grants premium
- **THEN** the system persists the account's expiry and reports its membership status

#### Scenario: Administrative revoke
- **WHEN** an Admin revokes premium
- **THEN** the authoritative entitlement becomes inactive and subsequent refreshed credentials reflect that state

#### Scenario: Reject unauthorized entitlement management
- **WHEN** a Guest, User or Moderator attempts to manage another account's membership
- **THEN** the operation is rejected without changing the account

### Requirement: Locked content containment

The system SHALL expose only reviewed title, structure and teaser metadata to callers without full premium access. Full statements, solutions, testcase data, quiz answers and derived private content SHALL remain inaccessible. Submission and Run SHALL require full access in addition to their existing authorization. Existing premium containment SHALL remain until all affected primary and secondary access paths enforce the shared decision.

#### Scenario: Free user views premium metadata
- **WHEN** a free or expired User views a published premium item
- **THEN** the response contains only safe teaser metadata and no private body or derived content

#### Scenario: Denied premium submission
- **WHEN** a free or expired User attempts a premium Run or Submit
- **THEN** no Judge call, submission, attempt, outbox entry or secondary event is created
