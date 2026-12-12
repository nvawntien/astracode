# progress.md — add-learning-roadmaps

## Verified state
- feature/learning-atomic-credit synchronized with #189 merge cc07b9a0. Baseline make test-quick and full NODE_OPTIONS=--no-experimental-webstorage GOTOOLCHAIN=go1.25.8 make test passed including 877 frontend tests, build, contracts, Compose and OpenSpec.
- Standalone Learning vet and strict change validation passed. Full Learning race suite via scripts/test-postgres.py --credit passed without skips in an isolated checkout with unchanged pkg/outbox from edd1cc62. Logs /tmp/c4taglog and /tmp/c4atomicfull.
- TestCreditCutover exercised real PG15.6 advisory transactions, rollback at solved/completion/Outbox/receipt inserts, stable replay after store recreation, digest conflict hold, gap rejection, concurrent recovery, later wrong outcome, reading-last and practice-last, retirement and non-reuse.
- Delivery used test Sarama session and owner-shaped fixtures. Existing Redis/mTLS process and R01–R03 tests passed independently.

## Last session
- #189 merged after owner PASS and 22 green checks. Original template handoff #135/7646734879 retained. Reading-only fixture covers progress across restart, authorization and account isolation. S2 and Membership routes returned 404.
- Recorded owner PASS and merged #183 with no source conflict. #164 also merged.
- Added optional coordinated credit store, shared Outbox binding, Sarama claim handling and Submission recovery. Existing schema 1 reading deployment remains independent.
- Historical coverage starts at ledger cutover plus retained marks. Publication never infers pre-cutover completions.

## Broken or unverified
- 2.1–2.3 remain open. S2 catalog returned 404. Official enrollment and active gateway/Redis/TLS/image bindings remain external.
- No authenticated owner transport, actual broker, Quiz recovery, production grants, shared relay or deployed journey verified. #182 and shared Outbox source are pending adoption.
- No runtime registration or migration allocation in this increment. Existing schema 1 and permanent contracts unchanged.

## Next action
- Reconcile schema, grants and registry with Codex1 and authenticated delivery with Codex2. Bind owner history and resolve unrelated shared-topic disposition before activation.
- Verify deployed staff/learner reading path with Codex3 as soon as S2 routes exist.

## Notes for reviewer
- Only the shared Outbox constructor and credit integration test require the learning_outbox tag. Keep schema 1 writers stopped after ledger cutover.
