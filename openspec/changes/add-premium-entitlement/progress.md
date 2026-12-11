# progress.md — add-premium-entitlement

## Verified state
- Branch: feature/add-premium-entitlement; base develop 9b3c1f7c8d50c3232a1ebafde2b6aee426d8beb6.
- Baseline: GOTOOLCHAIN=go1.25.8 make test-quick PASS, 15 strict OpenSpec items; log /tmp/codex4-final-sprint-baseline.log.
- M1-03 runtime source already merged; PR92 is a separate blocked platform/staging follow-up.

## Last session
- User assigned Codex4 Content Tracks/Membership/Learning and explicitly directed immediate implementation with small independent PRs.
- Implemented task1.1: TrackAccessMatrix (48 cases), UnsupportedTracks (24), ExpiryUsesInstantAndRequestClock (3), ZeroValueCannotAuthorize PASS; Go1.25.8 race/vet PASS.
- GOTOOLCHAIN=go1.25.8 make test PASS: Go tests/vet/race, existing benchmark module tests/syntax, website627/25files/typecheck/build23pages, Compose and all16 strict OpenSpec items. Log /tmp/codex4-premium-contract-full.log; whitespace PASS.
- PR125 source d57c90bc3e79fae6e110356296f9e53b9139b0ed; focused independent Codex source review found no defects (not formal GitHub approval). Hosted CI pending at last check:18success/2conditional skips/1running; final hosted results belong in PR/final.
- Coordination issue https://github.com/nvawntien/astracode/issues/124; Auth request PR108#issuecomment-7623705268; content request PR114#issuecomment-7623705246. No acknowledgements inferred.

## Broken or unverified
- No entitlement persistence, token propagation, checkout, content unlock or membership UI is implemented by the first slice.
- Auth source/migration allocation and content overlap requests await Codex9/Codex1/Codex8 response; no shared gateway/platform ownership assumed. Task1.2 remains open.

## Next action
- Shared contract implementation is published at https://github.com/nvawntien/astracode/pull/125. Obtain Codex9/Auth handoff and Codex1 migration allocation before task2.1; independent shared policy is ready for consumer review.
- Preserve existing authentication, outbox, AttemptID and all premium containment until every affected read/admission path passes.

## Notes for the reviewer
- No deployment, protected merge, archive or production change is authorized by this branch.
