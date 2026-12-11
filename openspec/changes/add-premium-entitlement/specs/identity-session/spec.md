## ADDED Requirements

### Requirement: Current entitlement in credentials

The system SHALL include the account's current premium expiry in issued access and refresh credentials when present. Refresh SHALL obtain the entitlement from the authoritative account already loaded during refresh, rather than trusting the presented token's entitlement. Successful mock checkout SHALL return renewed credentials. Missing or invalid entitlement claims SHALL provide no premium access. Administrative grant and revoke SHALL take effect at the next refresh, bounded by the access-token lifetime; existing suspension and logout-all invalidation SHALL remain effective.

#### Scenario: Refresh after entitlement changes
- **WHEN** an account refreshes after an Admin grants or revokes premium
- **THEN** the new credentials reflect the current stored entitlement rather than the prior credential

#### Scenario: Checkout returns usable credentials
- **WHEN** an authenticated User successfully completes mock checkout
- **THEN** the response contains new credentials carrying the persisted premium expiry

#### Scenario: Invalid claim cannot unlock content
- **WHEN** entitlement propagation is absent, malformed or untrusted
- **THEN** it does not authorize premium access
