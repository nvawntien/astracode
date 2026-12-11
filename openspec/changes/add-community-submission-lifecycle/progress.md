# progress.md — add-community-submission-lifecycle

## Verified state
- PR114 continues79fe83b9 on codex8/review-supersession-20261211; accepted shared Outbox3ce3892b subtree unchanged.
- Go1.25.8 baseline `make test-quick` and final `make test` PASS (627website tests/build,16strict OpenSpec); previous79fe83b9 hosted CI48803750538/OpenSpec48803750762:19PASS/3conditional skips.
- Actual PostgreSQL15.6:00004 immutable-revision and00005 lifecycle-transaction acceptance scripts PASS (all rollback-only cases).
- Actual `TestReviewLifecycleSQLProducerConformance` PASS:7parent scenarios/11leaves covering atomic publication/replay/concurrency/rollback, ordered pass+Pending, decision category and audited queue transitions.
- Actual `TestReviewSupersedePostgres` PASS:precheck/Pending/claimed retirement, release, retained inputs/pointers/publications, replay and terminal conflict.
- Actual17 `TestReviewDigest.*SQL` groups PASS:no skips, including concurrent creation/snapshot/replay/uncertainty/native precision/trusted retention/atomicity/window cases.
- Actual00007 legacy backfill/replay and restricted-nonowner privilege acceptance scripts PASS. Negative legacy corruption matrix and private transport are not claimed.
- Tasks20/23 unchanged;6.3–6.5 remain open because complete external authority/writer coverage is absent.

## Last session
- Executed focused existing fixture source under current user instruction; no old grant reused and no new permanent runner/framework.
- Corrected test-only pgx configuration: `service=''` wrongly requests an empty named service; clear inherited PGSERVICE and retain explicit endpoint/credentials.
- Preserved initial failures: migration container could not read0600 temporary copies; fixed only copied-file permissions. Then pgx service lookup and host-NAT server identity guards stopped before owning test writes.
- Used static Go1.25.8 test binary inside the existing PG network namespace, retaining loopback identity guards; never weakened fixture checks.

## Broken or unverified
- D01 Auth,D02 Submission,D04 bound trusted entitlement/freshness andD06 frozen-input Judge authority remain incomplete; successful admission/production Counts stays unavailable.
- Complete writer/backfill/canonical approval cutover, deployed access/transport/Kafka/security/capacity and runtime activation remain unverified.
- Earlier83-input manifest and consumed grants are historical; this source successor is not retroactively enrolled.

## Next action
- Finish source verification/publish the test correction and actual SQL handoff on PR114; Codex1 coordinates integration and candidate promotion.
- Implement Contest backend bridges independently under add-contests3.1/3.2/3.3 in isolated codex8/contest-backend-dependencies, per Issue129decision7624055717.
- No shared CI/CD/infra/native/gateway/production edits; final owning migration numbers stay with Codex1.

## Notes for the reviewer
- Existing cached postgres:15.6-alpine; each fixture1CPU/512MiB RAM/512MiB memory+swap/256MiB tmpfs, loopback published port; no external DB or host data volume.
- Successful lifecycle run4s and digest run8s; all preceding failed fixtures also removed. Final docker inspect confirmed absence; all test/Goose processes exited before removal.
- Raw synthetic logs remain /tmp/codex8-review-sql-79fe83b9; no credentials, content or personal data added to repository.
- Snapshot tests use synthetic fixture queues/clock; lifecycle tests use synthetic eligibility/precheck receipts. SQL PASS supplies no real Auth/Submission/TrackAccess/Judge authority.
