# progress.md — add-community-submission-lifecycle

## Verified state
- Branch/worktree: codex7/community-authority-integration, /home/vantien/.cache/astracode-codex7/worktrees/community-authorities; current developf847f8e1 normally merged after canonical142f77081d8. No source conflicts or other-owner source edits.
- Preserved canonical142 original1149eb664ed34 frozen blobs/candidates/receipts,23 original task IDs/statuses and merged13165f195b7 tasks8.1–8.6. Earlier actual SQL and source acceptance remain at those immutable commits/handoff.md; no scope upgrade.
- Baseline GOTOOLCHAIN=go1.25.8 make test-quick PASS; durable community-authorities-baseline.log under /home/vantien/.cache/astracode-codex7.
- Final NODE_OPTIONS=--no-experimental-webstorage GOTOOLCHAIN=go1.25.8 make test PASS: all Go tests/vet/race,764frontend tests/34files/build, Compose and30strict OpenSpec items; durable community-authorities-full.log in same cache.
- Focused Community go test -race and go vet PASS. TestEligibilityAuthoritiesBindCanonicalOwnersAndEarliestExpiry covers Problem/Quiz exact request identity and earliest expiry. Three further test groups cover denial/outage/corruption, ownership/readiness/containment, expiry/cancellation after ignoring owner calls.
- Strict change validation and own delta whitespace PASS. Four authority groups/27 subcases PASS. Peer technical review found no findings and independently reran focused tests; no designated ChatGPT verdict claimed.

## Last session
- Task9.1: added explicit outbound account/solve ports and canonical application observation adapter; no production always-allow implementation, cross-database read or copied owner business rules.
- Requests match139's bound request/author/review/revision/purpose; exact observations and raw int64 DISTINCT Accepted feed existing eligibility policy. Returns denial for bound negative evidence, unavailable for errors/stale/mismatched evidence.
- Requires explicitly supplied accepted lifetime; no production5s policy or native transport acceptance inferred. Rechecks earliest expiry and caller cancellation after owner calls; future/missing/expired evidence yields no admission.
- Task9.2: focused/full verification above; publish small source PR and issue127 handoff after commit. Actual owning admission must recheck returned evidence against frozen identity and complete reservations under existing locks.
- Confirmed local Node25.9.0 host WebStorage breaks inherited154 Learning test setup (localStorage.clear undefined); disabling only host WebStorage makes focused16/16 and full checks pass. No Learning/test/CI source edits; Codex3 informed in1357644284898.

## Broken or unverified
- D01 Auth/private transport and accepted freshness lifetime remain missing.139 offers real solve observations but no Auth, validity window or private workload acceptance. No public eligibility endpoint, admission or reservation writes added.
- D06 trusted Judge evidence and owning admission/precheck writers remain missing; exact proposed interfaces/failures/tests in1277644216284. Quiz structure uses existing immutable validator, never arbitrary RunCode proof.
- Original6.3–6.5 and Community8.4/8.5 remain open. Owning Decide currently rejects all approvals; Quiz approval/publication must be completed by Codex8 within existing transaction/Outbox, not direct production seed writes.
- Frozen candidate whitespace at00005_review_transactions_acceptance.sql42 is inherited byte-identical; no schema/Goose allocation or migration promotion. Historical consumed grants/receipts are not transferred.
- Hosted CI and designated exact-head ChatGPT review pending publication; SOURCE READY only, not MERGED/STAGED/DEMO VERIFIED. Digest promotion remains Codex1.

## Next action
- Obtain concrete127 owner handoffs for Auth/freshness/Judge and admission/approved cutover; consume them and existing UoW/Publications. Keep dependency-sensitive activation disabled and do not infer acceptance from silence.

## Notes for the reviewer
- New source is only outbound/review_authority.go and community/authorities.go/test; existing Community/domain/owner implementation unchanged. No env/service/migration/event/proto/gateway/CI/Platform changes.
