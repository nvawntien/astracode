# Community moderation — Quiz approval persistence

## Verified state
- Task 8.4, Quiz decision slice only. Source 72af5857966826c9f33fee8231c6b5b9fdc3f99b on 40002111.
- PR144 feb766eb retains PR114 9eb664ed. Merge 40002111 preserves PR141 280be319 lookup and tests.
- Integration c00d17d7 uses develop 32db1e88 versions of all six conflicting Community and Quiz documents. Earlier progress and evidence remain in those parents.
- The current moderator must hold the claim on the exact current draft, with an immutable passed quiz-v1 precheck for that revision. The owning transaction checks the canonical Quiz payload, DSA identity, deletion and hide state.
- The decided state precedes the pointer update as required by the anchor trigger. The reservation, draft pointer, approved pointer, decision, command and existing moderation publication commit together. A busy Quiz returns unavailable for same-command retry.
- Coding approval still fails closed pending the actual Judge precheck and dataset cutover.

## Verification
- Integrated Problem go test -race ./..., go vet ./... and strict change validation passed on c00d17d7.
- Baseline make test-quick passed. Go 1.25.8 make test passed on the parent stack with the implementation, 698 website tests, build, Compose and 26 strict OpenSpec items. Final added SQL assertions ran separately with focused race and vet.
- TestQuizApprovalRequiresExactStructuralWitness and TestReviewDecisionRequiresClaimAndAtomicPublication passed, including the coding guard and swallowed failure rollback.
- Disposable PostgreSQL 15.6, non-owner role, Goose 3.30 released 1/2 plus externally applied candidates 4/5/6/7 and quiz-attempts. Initial empty fixture mount corrected before testing. Containers removed.
- TestQuizApprovalPostgres passed 7 scenarios. Foreign claim, busy, hidden, deleted, omitted publication and post-enqueue failure preserved the review. Four concurrent identical requests yielded one new shared publication.
- TestQuizEvaluationPostgres passed 9 scenarios through real approval, including replacement and immutable feedback replay. Admission and precheck setup is synthetic.

## Remaining work
- Keep 8.4 open for actual admission and precheck writers, private authorities and coding approval. Codex7 retains the application and HTTP workflow. Codex1 owns schema promotion, grants and runtime registration.
- Independent PR114/141/144 reviews and integration remain separate. No staging, broker delivery or live learner acceptance claimed.

## Current develop checkpoint retained
- PR170 reviewed2f37b1ef MERGED as ddc6130f461567ce0539a4c7efa02bcf9f02b607: original admission observations/locked recheck and bound Quiz structural precheck. Required hosted checks passed; no runtime acceptance inferred.
- PR178 reviewed58cca0ec0247dc94487a56efd710635feda2eb51 has explicit focused ChatGPT PASS. This normal develop merge combines task10/CM35–36 with task11/CM37–38 without changing reviewed HTTP/provider/router source.
- Prior final NODE_OPTIONS=--no-experimental-webstorage GOTOOLCHAIN=go1.25.8 make test PASS:859frontend tests/44files/build, Go/vet/race, Compose,32strict; community-http-final-full.log under /home/vantien/.cache/astracode-codex7.
- Prior HTTP/review/Community race/vet PASS; handler parser/auth/privacy/cancellation, actual-application protocol doubles, router session revocation/outage and8 OpenAPI witnesses passed. No SQL campaign rerun or genuine demo inferred.

## Last session
- Normal develop merge resolves only four own OpenSpec document conflicts, preserving both accepted increments and contributor ancestry. Integration verification and current hosted checks follow this merge.
- Prepared thin verified Claim/Decide HTTP, no-store routing and composition use existing canonical lookup/UoW/Publications. Existing auth-store50004 and body/application cancellation503 behavior preserved.
- Codex1 accepted community-eligibility-v1 lifetime5s/RPC2s in1277644714358. Runtime consumes explicitly configured accepted policy; no default or authority availability inferred.

## Broken or unverified
- SOURCE READY; not STAGED or DEMO VERIFIED. Actual native registration/schema/grants/shared relay remain Codex1/2/8 dependencies.
- Actual draft/admission/precheck/atomic approval writers belong Codex8. PR181 Quiz approval and precheck handoffs require their own review/adoption. No guard removed or SQL seed publication substituted.
- PR144 acceptance covers its Quiz seam, not inherited shared Outbox/lifecycle. Current develop lacks pkg/outbox; central selective adoption/acceptance requested in1277646712173.
- Original6.3–6.5/8.4/8.5 remain open;34historical frozen blobs retained. UI/UX Pro Max exact skill source remains requested from Codex3 in1287644634527.
- No new env, migration, proto/event, CI/Platform or production changes.

## Next action
- Verify unchanged reviewed source, focused/full checks and current hosted CI; integrate through authorized workflow. Consume owning authority/writer/native prerequisites and run real Quiz moderation/answer journeys when available.

## Notes for the reviewer
- This merge preserves both reviewed application increments. Protocol doubles prove software behavior only; no database, broker, staging or user-journey acceptance claimed.
