# progress.md — add-learning-roadmaps

## Verified state
- feature/learning-reading-demo based on develop 369863a0, independent of #188.
- Go 1.25.8 make test-quick and full make test passed with NODE_OPTIONS=--no-experimental-webstorage, including 890 frontend tests, production build and strict OpenSpec. Standalone Learning vet passed.
- python3 services/learning/scripts/test-postgres.py passed with no skips after updating a two-template assertion. TestReadingProcessCandidateFixture exercised the actual reading process, PostgreSQL, Redis and mTLS without Kafka or shared Outbox.
- Verified staff create/edit, other-moderator denial, unpublished denial, explicit publication, public catalog, Free and Premium access, expired entitlement, follow, marks, Continue order, locked Trees, process restart and account isolation.

## Last session
- Added the unpublished data-structures template to existing staff authoring. Existing OS basics exercises Premium. No automatic publication or direct data insertion.
- #188 is independently mergeable with 22 successful checks and three skips. Focused review requested.

## Broken or unverified
- S2 GET https://staging.astracode.app/api/v1/learning/roadmaps returned HTTP 404 with zero response bytes. No authenticated browser or deployed restart acceptance.
- Local test uses the candidate ledger and fixture gateway identity. Official enrollment, staging bindings and gateway sanitization remain pending. Tasks 2.1–2.3 stay open.
- Practice requires #182, shared Outbox adoption, Quiz recovery, authenticated transport, ledger grants and cutover.

## Next action
- Codex1/2 promote and bind the reading runtime. Codex3 use the staff template through the authenticated browser and coordinate restart with Codex2.

## Notes for reviewer
- No changes to authorization, schema, deployment, shared dependencies or previous template content.
