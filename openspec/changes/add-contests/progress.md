# add-contests progress

## Verified state
- PR116 source c3f3bd5f99f54494c4a83dfb3a8dafbf5705dd94; owning persistence43782249, runtimeca9a8d80, finality guard28bedcef/c3f3bd5f; synchronized develope0cca3ab via c997bce5. Historical accepted a474532d/a6f7bc36 and consumed campaign evidence preserved.
- Tasks1.1–1.5,2.1,2.3,3.4 complete. Task2.1 evidence: all three TestSchedulerPostgreSQL groups PASS on the integrated owning schema/shared Outbox; deterministic Scheduler/Publisher and permanent validation checks PASS. Task2.3: directly affected Architecture/Flows/Data updated; strict validation/links/whitespace pass.
- Final integrated make test-quick and make test PASS (26 strict OpenSpec items), including merged Foundation/public UI. Contest module unit/race/vet/tagged compilation PASS separately (GOWORK=off, Go1.25.8).
- Exact c3f3bd5f hosted CI48819309432, Contest48819309388/OpenSpec48819309258 and companion checks:23SUCCESS/3conditional skips. Evidence-only successor must retain current-head check status separately.
- Actual final PostgreSQL15.6/Goose3.30 owning run:18named Authority/Scheduler/Lifecycle/Runtime suites PASS,12Authority subtests,0executed skips, exit0. Up/no-op Up and atomic Down refusal PASS; actual non-root Docker health/list + graceful shutdown exit0; container/socket cleanup verified.

## Last session
- Completed Contest00001 + expected schema1 read-only startup, metadata/draft/scheduling/rescheduling, public list/detail/standings and trusted own registration/Admin APIs. Management checks canonical Admin claims in application and HTTP; real Problem port receives validated original actor context.
- Durable receipt/projection/quarantine/correction plus bounded reconciliation/finalization reuse existing scoring, attempt revision and shared owning Outbox. Tests include publication rollback,32/8way retries, lost final COMMIT reply, pending rejudge, concurrent projection fence,101operations in100+1 batches, ordinary snapshots refusing finality and immutable final correction.
- Standalone server composes real PostgreSQL/Sarama/shared Outbox, peer-bound gateway/Redis revocation, health/schema and graceful shutdown. Both own Dockerfiles build. No second judging/ranking/scheduling framework or replacement native implementation.
- Final local images: runtime sha256:585cb51ed625cea9d7ff23dfd1510068858b3473d966ecfb484eaa67caa5a859; migrations sha256:51e91bea5766eca131660510b6de02f3a23273fa1e6ee1b2996c81e4ac52f4b7. Local artifacts only, not published/deployed.
- Full log commands/results retained in task-private home cache (codex5-runtime-integrated-{quick,full}.log and codex5-contest-final-sql.log). Initial disposable-schema grant failure corrected; incomplete /tmp-quota run retained as failure. Own TMPDIR/GOTMPDIR/logs moved to home cache; no other agent files removed.
- Official coordination Issue129; source review PR116. Public UI132/admin UI138 are merged by Codex3;4s results refresh remains Codex3-owned. Exact revision semantics answered in7626585070. Codex1/7/9 temporary pause does not transfer ownership.

## Broken or unverified
- CLI supplies no permissive Problem/Submission client: scheduling returns503 and submission/reminder capability remains false. Real private clients/verified actor/admission authority, Problem at-start statements and browser participation remain outstanding.
- Ordinary independent snapshots do not authorize freezing. Finalization requires a coherent authoritative FinalizationID across all committed-input batches; empty sets/all immutable fenced ABORTED sets use their owning closure proofs. Missing/mixed proof stays pending; current pending snapshots still refresh live rows. Product cutoff/correction decision remains with Orchestrator (Issue1297626152217/7626412479); no policy inferred.
- Admitted SQL finalization tests use controlled private-port evidence; actual remote/broker/gateway acceptance is not claimed. No rating or combined-finished completion, S3, benchmarking, deployment, tag or production operation.
- Full3.1–3.3/3.5–3.6 and M2-02/M2-03 remain open for actual integration. Merge requires designated independent ChatGPT PASS on exact head, applicable CI green and no unresolved blocking findings; no self-approval/merge recorded.

## Next action
- Request exact-head ChatGPT review and track CI on the evidence successor. On verified PASS/green/no-conflict conditions, apply the existing authorized develop merge procedure without another routine approval.
- Codex1 resumes native generation/ACL/gateway/migration coordination; Codex8 retains private transaction/metadata/statement/producer work; Codex2 owns deployment registration; Codex9 retains Reminder/Email. Record dependencies in129; do not take over paused owners.
