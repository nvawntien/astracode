Gate 1 Round 3 draft: only track restrictions required by accepted P2–P3 and the focused CM-12 correction are changed; overall Gate 1 remains pending. The moderation lifecycle is preserved.

## MODIFIED Requirements

### Requirement: CM-01 Authoring and moderation roles
The backend SHALL permit only authenticated Users, Moderators, and Admins to create coding problem drafts and perform authoring mutations subject to ownership and visibility checks. Before separately approved entitlement support, Beyond LeetCode creation and authoring mutations SHALL be denied for every role; only independently authorized staff inspection of isolated synthetic fixtures is permitted. It SHALL reserve publication and hiding for Moderators and Admins.

#### Scenario: Base-role user attempts authoring
- **WHEN** an authenticated User requests creation of a valid DSA coding problem draft or edits their own hidden DSA draft
- **THEN** the system accepts the operation

#### Scenario: Contributor attempts a moderation action
- **WHEN** a User attempts to publish or hide a coding problem, including their own
- **THEN** the system denies the operation

#### Scenario: Missing authenticated identity
- **WHEN** an authoring mutation, publication, or hiding is requested without an authenticated identity
- **THEN** the system rejects it before performing the operation

#### Scenario: Actor has an unsupported role
- **WHEN** an actor with an unsupported role requests an authoring mutation, publication, or hiding
- **THEN** the backend rejects the operation

### Requirement: CM-02 Contributions workspace access and states
The website SHALL provide the Contributions workspace to authenticated Users, send unauthenticated visitors to sign-in, and direct Moderators and Admins to the Admin Console. A Published DSA contribution SHALL be read-only in the Contributions workspace.

#### Scenario: Staff opens the Contributor Workspace
- **WHEN** a Moderator or Admin opens the Contributions workspace
- **THEN** the website directs them to administrative problem management

#### Scenario: Guest opens the workspace
- **WHEN** a Guest opens the Contributions workspace
- **THEN** the website directs them to sign-in with a return destination

#### Scenario: Base-role User opens the workspace
- **WHEN** an authenticated User opens the Contributions workspace
- **THEN** the website opens the Contributions workspace and offers draft creation

#### Scenario: Author opens a Published contribution
- **WHEN** a User opens their Published DSA contribution
- **THEN** the website shows a read-only Published state with navigation back to their contributions or to the problem
- **AND** it does not offer the draft editor or testcase mutation controls

### Requirement: CM-05 Ownership and draft mutation
The system SHALL permit a User to edit or delete only their own undeleted hidden DSA problem. Moderators and Admins SHALL be allowed to edit or delete any undeleted DSA problem regardless of author and visibility, subject to track immutability. Beyond LeetCode edits and deletion SHALL be denied for every role during the transition. Before entitlement support, a User SHALL be denied mutation of Beyond LeetCode even as a former staff author.

#### Scenario: Contributor mutates another author's draft
- **WHEN** a User attempts to edit or delete another author's hidden problem
- **THEN** the system denies the operation

#### Scenario: Contributor edits a Published problem
- **WHEN** a User attempts to edit or delete their own Published DSA problem
- **THEN** the system denies the operation

#### Scenario: Staff edits another author's Published problem
- **WHEN** a Moderator or Admin supplies a valid edit for another author's Published DSA problem
- **THEN** the system accepts the edit without requiring the problem to be hidden first

### Requirement: CM-12 Admin Console row actions
The Admin Console SHALL restrict access to problem management to Moderators and Admins. It SHALL offer editing and deletion only for eligible DSA rows, publication only for eligible Hidden DSA rows, and hiding only for eligible Published DSA rows. Supported Beyond LeetCode synthetic fixtures, whether Hidden or mistakenly Published, SHALL provide independently authorized staff inspection only, with no edit, delete, publish, hide, Testcase mutation, Run or Submit actions in list, detail or package views. Backend authorization SHALL remain authoritative regardless of available controls.

#### Scenario: Lower role opens administrative problem management
- **WHEN** a signed-in User opens administrative problem management
- **THEN** the console denies access to the management page

#### Scenario: Console displays both visibility states
- **WHEN** the console receives a hidden DSA and a Published DSA problem
- **THEN** both rows provide Open and Delete actions, the hidden row provides Publish, and the Published row provides Hide

#### Scenario: Premium draft has no publish action
- **WHEN** staff views a Hidden or mistakenly Published Beyond LeetCode synthetic fixture before entitlement support
- **THEN** only independently authorized inspection is available, with no edit, delete, publish, hide, Testcase mutation, Run or Submit actions in its catalog row, detail or package views
- **AND** direct mutation or execution requests remain subject to authoritative backend denial

### Requirement: CM-13 Publication
The system SHALL let a Moderator or Admin publish an undeleted DSA problem if none of its attached tags is inactive. Before entitlement support, Beyond LeetCode publication SHALL be denied even for staff and leave state unchanged. Unsupported tracks SHALL also be denied. Publication SHALL NOT require a testcase package, Reference solution, Automatic pre-check, or prior review decision.

#### Scenario: Publish without a testcase package
- **WHEN** a Moderator publishes a DSA problem without inactive tags and without a testcase package
- **THEN** the system marks it Published

#### Scenario: Inactive attached tag
- **WHEN** publication is requested for a problem with an inactive attached tag
- **THEN** the system rejects publication and does not change visibility

#### Scenario: Publish an already Published problem
- **WHEN** an Admin publishes an already Published DSA problem with no inactive attached tags
- **THEN** the operation succeeds and the problem remains Published

#### Scenario: Premium publication is denied
- **WHEN** a Moderator or Admin attempts publication of a Beyond LeetCode draft before entitlement support
- **THEN** the operation is forbidden and the draft remains Hidden

### Requirement: CM-14 Hiding and author editing
The system SHALL let a Moderator or Admin hide an undeleted DSA problem regardless of author or current visibility. Beyond LeetCode hiding SHALL be forbidden for every role during the transition. Hiding a Published DSA contribution SHALL make it eligible for its author's hidden-draft editing and testcase mutation permissions again.

#### Scenario: Hide a Published contribution
- **WHEN** a Moderator hides a Published DSA problem owned by a User
- **THEN** it becomes Hidden and that User can edit it and manage its testcase package again

#### Scenario: Hide an already hidden problem
- **WHEN** an Admin hides a DSA problem that is already hidden
- **THEN** the operation succeeds and the problem remains hidden

#### Scenario: Hiding does not grant premium author access
- **WHEN** staff hides a mistakenly Published Beyond LeetCode problem authored by a current User
- **THEN** hiding is forbidden, visibility is unchanged and the User cannot edit it or manage its package

### Requirement: CM-15 Testcase package permissions
The system SHALL allow a User to read testcase metadata for their own undeleted hidden or Published DSA problem and to upload, replace, or delete a package only while their own undeleted DSA problem is hidden. Moderators and Admins SHALL have those package-management permissions for any undeleted DSA problem, including Published problems. Staff SHALL be allowed to inspect testcase metadata for supported Beyond LeetCode fixtures under existing authorization and visibility rules; all Beyond LeetCode package mutations SHALL be forbidden for every role. Before entitlement support, a User SHALL be denied Beyond LeetCode package reads and mutations even as author.

#### Scenario: User manages an owned hidden package
- **WHEN** a User requests testcase metadata, a valid upload or replacement, or deletion of an existing package for their own hidden DSA draft
- **THEN** the system permits the operation under the existing package validation rules

#### Scenario: Contributor mutates a Published package
- **WHEN** a User attempts to upload, replace, or delete a testcase package for their Published DSA problem
- **THEN** the system denies the mutation even though the author can read its metadata

#### Scenario: Other author's package
- **WHEN** a User requests testcase metadata or a package mutation for another author's problem
- **THEN** the system denies access

#### Scenario: Staff replaces a Published package
- **WHEN** a Moderator or Admin supplies a valid replacement package for another author's Published DSA problem
- **THEN** the system permits the replacement

#### Scenario: Former staff author cannot access premium package
- **WHEN** a current User requests metadata or a package mutation for their Beyond LeetCode problem
- **THEN** the request is denied without returning package metadata or modifying package state

#### Scenario: Staff cannot mutate a premium package
- **WHEN** a Moderator or Admin uploads, replaces or deletes a Testcase package for a synthetic Beyond LeetCode problem
- **THEN** the operation is forbidden before storage or metadata changes
