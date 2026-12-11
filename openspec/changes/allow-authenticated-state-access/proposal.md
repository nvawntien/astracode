Follows: ADR-0004, ADR-0011, ADR-0013, ADR-0016

## Why
Repeated source-address disagreement blocks authenticated Terraform state access, preventing a sealed S2 shutdown plan and safe staging recovery. The Orchestrator explicitly accepts the increased exposure of the authenticated state endpoint and authorizes permanent removal of its IP restrictions.

## What Changes
- Permit network reachability of the existing state account independently of operator IP while retaining Entra authentication, private containers, scoped RBAC, HTTPS, Shared Key disabled and anonymous access disabled.
- Preserve the separate backup and receipt policies, state contents/lineage/locking, resource identities and all existing permissions.
- Reconcile the owning bootstrap Terraform, focused guards/tests and normal state-access instructions. Record a narrow superseding ADR without editing immutable accepted ADRs.
- Explicit owner decision authorizes this exact source and operational scope; source review, CI and actual state/locking proof remain distinct evidence, never inferred.

## Capabilities
### New Capabilities
None.
### Modified Capabilities
- `environment-delivery`: authenticated state endpoint reachability without an IP allowlist.

## Impact
NON-BREAKING service/release interfaces; intentional state network-policy change. No API/event/migration/VM/topology/RBAC/backup changes. No new infrastructure or deployment engine. S2 session and protected deployment approvals retain their existing boundaries.
