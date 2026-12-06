## ADDED Requirements

### Requirement: ED-11 Track-aware content inventory checkpoint
For a track-aware content release, managed activation SHALL withhold serving and judging authorization after owning migration verification until quiescent separate owning inventories and independently reviewed provenance pass for the exact operation, release, configuration, database identities, owning versions and current node identities. The checkpoint SHALL include soft-deleted content and every historical submitted content identity/title association. Unknown, incompatible, stale or unverified evidence SHALL stop activation with a visible recovery condition; neither default classification nor staff identity constitutes provenance. Existing approvals, deadlines, leases, contest rules and recovery boundaries SHALL remain authoritative.

#### Scenario: Quiescent compatible content inventory
- **WHEN** old writers have exited and the current operation's owning inventories match independently reviewed DSA provenance and the approved schema constraints
- **THEN** the system records a bound inventory PASS before admitting any serving or judging process

#### Scenario: Imported or unknown historical association
- **WHEN** a historical association identifies premium or unknown content, lacks independent provenance or cannot be resolved to an inventoried identity
- **THEN** activation stops before serving admission and retains history without reclassification, deletion or sanitization

#### Scenario: Soft-deleted content lacks provenance
- **WHEN** a soft-deleted content identity or its historical association has no reviewed provenance
- **THEN** it blocks activation in the same way as active content

#### Scenario: Missing or altered protection definitions
- **WHEN** required owning constraint definitions, validation state, database identity, schema history or release catalog cannot be verified
- **THEN** no content-inventory success or serving authorization is issued

#### Scenario: Stale or replayed inventory approval
- **WHEN** proof belongs to another operation, release, configuration, node boot, owner snapshot or database
- **THEN** the system refuses it and requires fresh quiescent exports and independent review

#### Scenario: Poller skips the content gate
- **WHEN** a rollout caller directly requests serving or judging authorization without the current verified inventory result
- **THEN** the separate permit authority denies admission regardless of caller order or a supplied success flag

#### Scenario: Approval expires during content review
- **WHEN** the operating window, operation deadline, lease or current node identity becomes invalid while evidence is pending
- **THEN** admission remains closed, existing permissions are revoked and recovery requires a new exact approval without deadline extension

### Requirement: ED-12 Verified Problem before strict content consumers
For a track-aware content release, managed activation SHALL verify the exact authorized Problem instance's readiness and DSA track-aware learner metadata before authorizing strict Submission consumers. Missing, unknown, premium or ineligible metadata SHALL fail closed. The proof SHALL remain bound to the current operation, Problem instance, release, configuration and node identity, independently of rollout call order. Existing private testcase-limit verification, Submission termination, transactional outbox and result-correlation safeguards SHALL remain unchanged.

#### Scenario: Problem first and then Submission
- **WHEN** content inventory passes and the exact Auth and Problem instances become ready with valid DSA learner metadata
- **THEN** strict Submission startup is authorized only after those checks pass and later readiness and smoke still precede tester access

#### Scenario: Old or unsupported metadata response
- **WHEN** the Problem capability response omits track or returns an unknown or unsupported classification
- **THEN** Submission startup is denied without fallback or DSA inference

#### Scenario: Premium or hidden learner metadata
- **WHEN** the chosen learner fixture is premium, hidden or otherwise ineligible
- **THEN** the capability gate fails and grants no Submission or Judge startup permission

#### Scenario: Problem proof becomes stale
- **WHEN** Problem is replaced or its observed release, configuration or node identity changes after verification
- **THEN** dependent authorization cannot use the old proof and fresh verification is required

#### Scenario: Direct consumer authorization before readiness
- **WHEN** a caller requests Submission admission before current Problem readiness and track verification
- **THEN** the permit authority rejects the request even after schema and inventory checks passed

#### Scenario: Required fixture is absent
- **WHEN** the previously approved retained DSA fixture cannot be verified
- **THEN** activation stops rather than manufacturing content or weakening metadata validation

### Requirement: ED-13 Narrow track metadata cache authority
Staging SHALL permit Problem's approved v2 submission-metadata cache operations while keeping unrelated keys, commands and service identities inaccessible. A legacy cache entry SHALL never authorize track-aware admission. Cache verification SHALL preserve runtime credential secrecy and all server-side content-containment checks.

#### Scenario: Approved v2 cache operation
- **WHEN** the authorized Problem identity accesses its valid v2 metadata through the reviewed operations
- **THEN** the operation succeeds and both cold and warm admission retain mandatory track validation

#### Scenario: Legacy or unrelated Redis access
- **WHEN** that identity requests legacy metadata, another service's private keys or an unapproved command
- **THEN** cache authorization denies the operation without broadening selectors or commands
