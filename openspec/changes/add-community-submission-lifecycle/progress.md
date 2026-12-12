# progress.md — add-community-submission-lifecycle

## Verified state
- Reconciliation: codex7/reconcile-community-openspec, base develop e0cca3ab (Foundation95 + Community131 + Contest132); documentation only in this change folder.
- Original PR114 source: 9eb664ed8a8b10b85f8d11c3bc1ed7a486039b17; all 34 non-core files restored byte-identically, including candidate SQL/manifests/receipts. Original sections 1–7 and all 23 checkbox IDs/statuses retained (20 complete).
- Merged Community source: 65f195b7b90cc096822a326dee9376f24643d66f; actual develop merge bc1c685a96ac0e75d4e8ea072be6dca2b6a3eb9c. Original 1.1–1.6 map to 8.1–8.6 (four complete, 8.4/8.5 open).
- PR114 actual PostgreSQL15.6: 00004/00005 rollback-only acceptance, TestReviewLifecycleSQLProducerConformance (7 parents/11 leaves), TestReviewSupersedePostgres, 17 TestReviewDigest.*SQL groups without skips, and 00007 legacy backfill/replay + restricted-nonowner privilege scripts PASS.
- PR114 quick/full PASS (627 website tests/build, strict OpenSpec16/16); prior79fe83b9 CI48803750538/OpenSpec48803750762:19PASS/3conditional skips. SQL uses synthetic queues/clock and eligibility/precheck receipts, not real owner authority.
- Community 8.1 dependency409b2cdd:14 selected PR11479fe83b9/PR125d57c90bc files reused byte-for-byte; 8.2/8.3 application tests/race/vet PASS, transaction doubles only.
- Community PASS: TestCommunitySubmissionEligibility, TestCommunityClaimCanonicalBindingAndReplay, TestCommunityDecisionAtomicPublicationAndPrivacy, TestCommunityDecisionRollbackAndUnavailableApproval, TestCommunityClaimAccessAndCanonicalLookup, TestCommunityCommitUncertaintyIsRetainedAndReplayDoesNotMutate.
- Community8.6: implementation8eadd4a3 quick/full PASS (Go/vet/race, website627tests/build23pages, Compose, OpenSpec16/16); hosted19SUCCESS/3conditionalSKIPPED, Issue127 handoff. Actual ChatGPT PASS65f195b7 recorded in PR131 comment7624841282; no new-head review inferred.

## Last session
- Restored original owner artifacts; reconciled six core paths, preserved CM-25–31 and appended unchanged CM-32/33. No behavior conflict found; historical gates distinguished from current integration authority and later actual evidence.
- Verify PASS: `openspec validate add-community-submission-lifecycle --strict --no-interactive`; `openspec validate --all --strict --no-interactive` (25/25); 34 blob/SHA256 equalities, 23 original + 6 mapped task records, exact requirement preservation, 13 relative links, scope and six-core-file whitespace checks.
- Permanent contract/lifecycle validators PASS with the existing repository-check virtualenv (system Python lacked jsonschema); 62 Markdown files/296 links. No Go/full/resource execution or old-grant reuse for this planning-only pass.

## Broken or unverified
- Whole staged whitespace check reports one inherited trailing space at contracts/00005_review_transactions_acceptance.sql:42, byte-identical to9eb664ed. Preserved under the explicit immutable-blob requirement; reconciled core whitespace PASS.
- Original6.3–6.5 remain open: D01 Auth/D02 Submission/D04 trusted entitlement+freshness/D06 frozen-input Judge authority, complete writer/backfill compatibility and authoritative both-kind coverage are incomplete. Admission and production Counts remain unavailable.
- Community8.4 admission/precheck completion/canonical approval-publication cutover and8.5 queue/UI remain incomplete; existing Reserve expects an admitted cycle and approval remains unavailable pending cutover.
- Negative legacy corruption matrix, private transport, deployed access/Kafka/security/capacity, public registration and runtime activation remain unverified. SQL fixtures supply no real external authority.
- Historical documents/accepted receipts remain immutable; earlier unexecuted labels apply to their checkpoints. Consumed grants/83-input manifest do not enroll this successor or authorize new execution.

## Next action
- Publish this canonical doc resolution for PR114 synchronization: six core add/add conflicts still need these exact versions restored during the owner merge; other inherited conflicts0. No artificial runtime-branch ancestry or source adoption.
- Do not touch source/runtime, active migrations/schema versions, shared ledgers, released candidate bytes, gateway/proto/events or production configuration.

## Notes for the reviewer
- PR1149eb progress records earlier fixture failures, eventual successful lifecycle4s/digest8s runs and verified cleanup. Source progress/evidence are accessible at the immutable commits; current summary does not upgrade historical receipt scope.
