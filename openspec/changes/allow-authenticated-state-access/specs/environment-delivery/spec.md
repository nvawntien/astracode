## ADDED Requirements

### Requirement: ED-11 Authenticated state access without source-address admission
Terraform state SHALL be reachable over authenticated encrypted transport without an operator source-address allowlist. Anonymous and Shared Key access SHALL remain disabled, and existing per-environment container authorization, state lineage and native locking SHALL remain intact. Other storage purposes SHALL retain their existing independent policies.

#### Scenario: Authorized operator changes network
- **WHEN** an existing authorized state operator uses another Internet connection
- **THEN** state access does not require IP discovery, a temporary firewall rule or firewall restoration
- **AND** the existing container authorization and state lock still apply

#### Scenario: Unauthorized state access
- **WHEN** an anonymous caller or a caller without the required container authorization reaches the state endpoint
- **THEN** it cannot read or modify state, and network reachability supplies no authorization

#### Scenario: Account-specific policy update
- **WHEN** the approved state-network policy is reconciled
- **THEN** retained state and permissions remain unchanged and backup and receipt storage retain their prior policies
