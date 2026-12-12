# progress.md — add-learning-roadmaps

## Verified state
- Enrollment recovery: HEAD9ce7babc, merge target74fc5daa87142d640357f724cdff39d22db27371, branch codex1/learning-enrollment at /var/tmp/codex1-learning-enrollment-20261212. User reports #169/#175/#188/#189 merged and R04 closed; accepted implementation retained.
- Go1.25.8 GOWORK=off: go test ./..., go test -race -count=1 ./..., go vet ./... PASS; root go list ./services/learning/... PASS. PostgreSQL/process tests skip without fixtures; no SQL/runtime acceptance inferred.
- openspec validate add-learning-roadmaps --strict --no-interactive PASS; bash -n scripts/verify.sh PASS. Root enrollment remains exactly once per existing list.
- #188 synchronized with #189 merge cc07b9a0. make test-quick, standalone Learning tests, vet and strict change validation passed.
- R04 TestCreditCutover reproduced legacy success before the guard. scripts/test-postgres.py --credit then passed the Learning race suite without skips using unchanged pkg/outbox from edd1cc62 in isolation. Rejected legacy calls left zero effects. Recovery and replay left one solve, receipt, completion, Outbox fact and publication.
- TestCreditCutover exercised real PG15.6 advisory transactions, rollback at solved/completion/Outbox/receipt inserts, stable replay after store recreation, digest conflict hold, gap rejection, concurrent recovery, later wrong outcome, reading-last and practice-last, retirement and non-reuse.
- Delivery used test Sarama session and owner-shaped fixtures. Existing Redis/mTLS process and R01–R03 tests passed independently.

## Last session
- Compared schemas before merge: numbered00001 and accepted reading candidate SHA2561e5edc33802a8f23107079cbe4c5ecfa3227d887edd88e993d0c18a5fd72ebb2 match. #188 credit proposal is separate SHA256955e870addf8bd6655c5483923dc841b948afa2e6394c331f58bd4a16df3f0e8; #189 content does not change schema1. No repin/renumber/composite SQL.
- Restored existing own enrollment through ordinary no-commit merge; only design/progress conflicts resolved in working files. No manual staging, commit, push or external messages. Git merge auto-populated its index; conflict stages remain for parent to finalize.
- #189 merged after owner PASS and 22 green checks. Original template handoff #135/7646734879 retained. Reading-only fixture covers progress across restart, authorization and account isolation. S2 and Membership routes returned 404.
- Recorded owner PASS and merged #183 with no source conflict. #164 also merged.
- Added optional coordinated credit store, shared Outbox binding, Sarama claim handling and Submission recovery. Existing schema 1 reading deployment remains independent.
- Historical coverage starts at ledger cutover plus retained marks. Publication never infers pre-cutover completions.

## Broken or unverified
- Tagged go test -tags learning_outbox ./... blocked by absent go-judge-system/pkg/outbox and /postgres. Parent separately adopts reviewed478e tree; no shim or business edit here.
- Actual unchanged numbered SQL verification is preserved: Goose3.30.0 Up/repeat-Up, empty Down/reapply, retained-data Down refusal with byte-identical before/after dump and ledger1|t; TestLearningPostgres race passed eight groups plus five expiry leaves without skips in a bounded PostgreSQL15.6 fixture, removed with absence verified. Completion proposal/shared Outbox require separate cutover evidence. Initial1 is not merged/applied; actual S2 has no Learning. No infrastructure/full-repository repeat run.
- 2.1–2.3 remain open. S2 catalog returned 404. Official enrollment and active gateway/Redis/TLS/image bindings remain external.
- No authenticated owner transport, actual broker, Quiz recovery, production grants, shared relay or deployed journey verified. #182 and shared Outbox source are pending adoption.
- No runtime registration or migration allocation in this increment. Existing schema 1 and permanent contracts unchanged.

## Next action
- Parent reviews six-path enrollment delta and finalizes merge index/commit; reading enrollment does not depend on shared Outbox or tagged Practice checks; preserve source and accepted R04/Practice/legacy ApplySolved semantics. Tasks2.1–2.3 stay open.
- Reconcile schema, grants and registry with Codex1 and authenticated delivery with Codex2. Bind owner history and resolve unrelated shared-topic disposition before activation.
- Verify deployed staff/learner reading path with Codex3 as soon as S2 routes exist.

## Notes for reviewer
- Only the shared Outbox constructor and credit integration test require the learning_outbox tag. Keep schema 1 writers stopped after ledger cutover.
