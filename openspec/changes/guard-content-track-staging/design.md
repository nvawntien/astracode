## Context

See proposal.md. Base is merged M1-03 `eff1bd491e5ac03d76248430652f09997cba9dbc`. Source inspection: `activation.py` calls reconciliation then activates the entire App group; `Authority.admit` checks schema but not content provenance; `app_rollout.py` checks GetTestCase only after Submission is started; `pkg/cmd/judge-rollout-probe` does not inspect GetProblem track; `redis_acl.py` grants v1 metadata access. Actual Azure preflight is in preflight.md; installed revisions remain unverified while VMs are off.

Follows Accepted ADR-0013 (power/window, independent delivery approval, host authority), ADR-0011 (owning forward migrations), ADR-0005 (compatibility classification), and existing deployment/security/codebase documents. Relevant targets: NFR-D01/D09/F03/S08/S09. No accepted ADR or canonical spec edits.

## Goals / Non-Goals

Enforce existing M1-03 prerequisites in the trusted host before its permit issuer admits serving processes. Retain the current lease, operation journal, node epoch/boot, migration locks, termination proofs, executor digest and failure/recovery checks. No Azure or database privilege expansion. Application/poller identities receive no additional database access, provenance-approval authority or arbitrary command capability.

No entitlement, production, down-migration mechanism, fleet framework or imported-history repair. Existing retained S2/S3 DSA fixtures are prerequisites; do not insert premium fixtures into operational data. A missing original fixture/provenance stops activation rather than bootstrapping around this gate.

## Decisions

### D1 — Enforce at the issuer, under the existing operation

After all old App/Worker writers exit and owning migrations/catalog verification pass, enter a bounded `awaiting-content-inventory` checkpoint. Withhold all application/judging permits. Continue existing authorization/lease/contest/epoch/deadline checks throughout; never extend the deployment timeout or daily/owner window. Missing proof before the existing deadline invokes the existing recovery-required path, keeps ingress closed and revokes permits.

The privileged issuer requires a verified inventory receipt for this exact operation before `admit` of any App process. A poller call order or a manually set PASS flag cannot supply authority. Reset this proof on begin/revoke, lease loss, node restart, release/config/schema change or recovery; do not cache it across operations. Unsupported future owner versions/classifications stop for reviewed reconciliation. The current reviewed tuple is Auth 1 / Problem 2 / Submission 1; M1-13 must review its own later version before these exports can be reused.

### D2 — Owning read-only exports; independent provenance remains external

Use existing authorized **operator** access, not the poller/fencer, to execute fixed Problem and Submission exports in separate repeatable-read read-only transactions after the checkpoint. The fencer currently has only control-schema grants; granting it table access or distributing service credentials to the poller is rejected. The implementation must reuse the protected operator's existing owning credential path and verify the owning DB/system identity; no new login/grant is authorized. If actual preflight shows no existing authorized path, stop for an operator decision instead of adding permissions.

A fixed root-only operator helper binds the issuer challenge, stopped-writer observations, exact source/release/config, owner versions and catalog/CHECK fingerprints, both node epochs/boots, snapshot hashes and creation time. Files stay private, regular, root-owned and non-writable by poller/workloads, under a fixed operation directory. No supplied SQL, connection string, command or path is accepted from workflow/member input. Record both validated CHECK definitions against the approved owning migration/catalog, not just their names. Include soft-deleted Problem rows and every historical Submission identity/title digest; export no account data, source, actual title or testcase payload.

An independent owner/release reviewer audits original/imported provenance and explicitly approves the existing provenance manifest's exact digest and immutable review reference. The operator installs that reviewed manifest through the protected path. No code manufactures DSA assertions, approval or reviewer identity. Reuse the M1-03 verifier against the actual exports; the issuer recomputes hashes and verifies the challenge, fresh quiescence and result. The output receipt, rather than an input boolean, records PASS. A stale/different operation, digest, node identity, database, unknown/imported association or any unverified evidence STOPs before any serving activation. An intervening write before admission invalidates proof and requires new exports and review.

This operator checkpoint is bounded by the existing operation/window. If independent review cannot finish within that deadline, retain the failed operation and recover under a new exact approval; do not loosen timers or replay a prior PASS. Purely automatic DSA-backfill approval and cross-database service queries are rejected alternatives.

### D3 — Problem first; issuer barrier for Submission

After inventory PASS, activate only Auth and Problem, verify their exact image/config, current Pod/boot and readiness, then invoke a private track-aware GetProblem probe for the already-bound Published DSA fixture. Use the existing approved fixture tester identity with role User, never a staff/owner bypass. Require GetProblem field 6 exactly `dsa`, matching positive identity and finite expected limits (seconds/MiB converted to the existing ms/KiB probe expectations). Verify positive count/version and execution limits separately through GetTestCase; GetProblem has no testcase-count or visibility field. A successful User/non-owner learner request establishes the existing publication check. Probe missing/unknown/premium/Hidden metadata fails closed. Keep existing private GetTestCase execution-limit verification; never print its signed URL or package contents.

Only an issuer-verified Problem proof bound to this operation and observed Problem Pod/image/config permits Submission admission. Recheck identity/freshness at admission and permit renewal; a replaced Problem or expired authorization revokes dependent startup/permits rather than falling back. Start remaining App processes, then Judge, then existing smoke; open tester ingress only after unchanged success checks. Direct Submission admit before either proof must fail, even if the poller skips a step. Both probe and host package require independent reviewed deterministic installation/hash readback; no old-host/new-consumer serving state is supported.

### D4 — Exact Redis v2 ACL

Change only Problem's metadata selector from `~problem:submission:v1:*` to `~problem:submission:v2:*` with existing get/set/del operations. Retain its logout cutoff reads, PING/HELLO, denied default user and service credential separation. No all-key/all-command grant and no v1 fallback. Test real Redis allow/deny plus live cache hit/miss evidence through the authorized service path; don't expose credentials or corrupt persistent premium data to manufacture coverage.

### D5 — Publication and approved live verification

R01 is operational: verify exact merged follow-up source, passing CI, approved platform/probe hashes and compatible executor binding; Admin enables only the existing protected publication path when ready. Native review must use the designated independent maintainer for this non-M0-13 release. The M0-13 owner-only exception does not transfer. A green verification workflow with skipped publish is not an immutable release. Verify canonical OCI bytes and write-once receipt through existing publisher/reader scopes; this CLI's denied receipt list is not grounds for a grant or shared-key fallback.

S3 rehearses disposable/retained test data with reviewed rehearsal receipts only; S2 final acceptance uses the canonical source that includes M1-03 and this separately reviewed correction. No claim that the original M1-03-only receipt includes these privileged platform changes. Main workflow registration/helper parity and host installation follow existing reviewed mechanisms; any necessary protected-main maintenance diff needs its own exact independent review, not an unreviewed copy.

Approved windows: S3 2026-12-06 12:00–14:00 UTC; S2 2026-12-07 02:00–04:00 UTC. No startup before them or automatic extension. Recheck actual off-time, native schedules, window representation, emergency access and cost allowance before power. Existing native cutoffs remain S3 18:30 / S2 11:00 UTC. Attended close/drain/deallocation must finish by the **earlier approved session end**. Verify the host's actual lease/deadline does not outlive that approval; inability to represent the bound stops startup/activation for explicit operator resolution. No schedule/permission changes are silently inferred from window approval.

## Interface and documentation impact

`contracts/README.md` and `inventory-receipt.schema.json` describe the private operation-bound proof. **BREAKING operator/runtime behavior:** old/missing evidence cannot activate a track-aware release. **NON-BREAKING public wire:** no REST/protobuf/event change. Add fixed root operator checkpoint actions and narrow existing host RPC steps only; peer UID restrictions and unknown-input rejection remain. Update deployment.md, security.md, lifecycle/README.md, release/README.md and the M1-03 handoff after implementation; no product/canonical/accepted ADR edits.

## Risks / Trade-offs

- Independent provenance review inside a bounded operation can expire: fail closed/recover, never claim the review is automatic.
- Existing retained data may have unknown provenance or no bound DSA fixture: stop/escalate; neither backfill nor a working smoke test proves safe history.
- Existing installed drain/RBAC/bootstrap fixes differ from repository source: read actual hashes/state before proposing installation; retain prior recovery-required journal and use exact recovery, never reset it.
- New Problem proof dependencies can revoke consumers after replacement: require exact lifecycle tests and source/image binding; don't change Submission application persistence/correlation/outbox.
- Initial Problem schema advance has no previously verified schema-compatible fallback: existing ED-07 refuses schema downgrade; retain data and forward-fix with a new exact approval. Disposable rollback tests and live compatible recovery are separate evidence.

## Migration Plan

Gate 1 independent design review → implement/test in this separate branch → independent Gate 2 → exact-source merge/publication → approved deterministic host/probe/ACL installation with closed admission and retained state → S3 negative/order/recovery rehearsal → independent rehearsal review → separately approved S2 canonical deployment with real provenance checkpoint → live A01–A24 mapping and cleanup → independent final staging review. Do not archive either change in this authorization.
