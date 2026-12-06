Implements: F-02 | Addresses: NFR-D01, NFR-D09, NFR-F03, NFR-S08, NFR-S09 | Follows: ADR-0005, ADR-0011, ADR-0013

## Why

M1-03 merged at `eff1bd491e5ac03d76248430652f09997cba9dbc`, but its mandatory historical-provenance gate is not called by managed activation. The current host starts all App workloads before checking Problem metadata, and its Redis ACL still names the retired v1 metadata prefix. Live S2 acceptance cannot safely proceed through that sequence.

## What Changes

- **BREAKING operator activation behavior:** for the reviewed track-aware release/schema, withhold all serving/judging permits after owning migrations until separate quiescent owning inventories match independently reviewed provenance bound to this exact operation, release and node identities. Missing evidence stops recovery-safe; never infer provenance from DSA backfill.
- Start and verify Auth/Problem before granting Submission startup permission. Validate actual GetProblem field 6 as exact `dsa` and preserve the existing private GetTestCase execution-limit check. No public RPC/REST/event wire change.
- Replace the Problem metadata Redis ACL's v1 prefix with exact v2 permissions; preserve all other ACL restrictions.
- Prepare deterministic host/probe installation evidence and negative tests; rehearse the approved correction in S3, then use protected canonical publication and native deployment approval for S2.
- Record actual inventory, source/image/schema, DSA/secondary-path and cleanup results. Publication controls remain protected Admin actions; a green packaging workflow with a skipped publisher is not a release.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `environment-delivery`: content-track-specific pre-serving provenance and Problem-first admission gates, narrow cache access, and real staging evidence.

## Impact

Bounded follow-up to M1-03, on `feature/guard-content-track-staging`; separate PR and independent Gate 1/Gate 2 before privileged installation or merge. Scope: existing host activation/permit and owner-operator interfaces, the private deployment probe, exact Redis ACL, focused tests and deployment/security/runbook documentation. Existing operator privileges are reused; no new Azure role, DB reader grant, public endpoint, scheduler or fleet controller.

Not authorized here: production, premium/entitlement activation, service business-rule changes, notification contracts/producers, Submission schema/outbox redesign, database repair/down migration, lease/epoch bypass, executor policy changes, resource replacement or changes to another member's worktree. Accepted ADRs and canonical specs remain untouched. Original M1-03 stays merged and unarchived; this proposal does not claim live acceptance.
