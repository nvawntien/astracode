# progress.md — add-quizzes

## Verified state
- Branch/worktree: codex7/quiz-owning-composition, /home/vantien/.cache/astracode-codex7/worktrees/quiz-runtime. Current developf847f8e1 normally merged; source provenance preserved.
- Normal144feb766eb merge6563c4d8 reused exact Codex8 QuizEvaluation/registry/SQL/test source and accepted Outbox. Five Quiz artifact conflicts resolved to Codex7 superset plus owning evidence; canonical142 Community artifacts retained. No source conflicts.
- Integrated baseline GOTOOLCHAIN=go1.25.8 make test-quick PASS; quiz-owning-baseline.log under durable /home/vantien/.cache/astracode-codex7.
- Final NODE_OPTIONS=--no-experimental-webstorage GOTOOLCHAIN=go1.25.8 make test PASS: all Go module tests/vet/race,773frontend tests/36files/build (includes /quizzes/[id]), Compose and31strict OpenSpec items. Durable quiz-composition-final-full.log in same cache.
- Focused Problem container/HTTP/Quiz/postgres race tests and HTTP/container vet PASS. New router tests cover Guest read, authenticated typed claims, mandatory POST before body parsing, invalid role/session/cutoff refusal, no-store and default absent routes.
- Actual PostgreSQL15.6 + official Goose3.30.0: TestQuizHTTPCompositionPostgres PASS0.08s with -race, real Router/auth/handler/evaluator/owning store/shared Outbox. Unchanged TestQuizEvaluationPostgres ALL9 scenarios PASS in same fresh fixture; original144 evidence preserved.
- SQL path covers safe GET, Guest POST401, stale409/no writes, committed feedback, same-attempt one receipt/fact/publication, changed actor409, hidden read/new answer/replay404 and deleted read/replay404. Synthetic approved fixture only, never production moderation acceptance.
- Fixture used released1/2 + unpromoted lifecycle4/5/6/7 and unallocated Quiz candidate; no active history/schema edits. Exact own container ID verified and removed; cleanup confirmed. Durable logs quiz-compose-sql/integrated-http-tests.log, integrated-http-race.log, cleanup.log.

## Last session
- Task6.1: normally integrated existing144 primary adapter; no second repository/grader/Outbox and no Code8 source edits.
- Task6.2: added concrete ProvideQuizHandler(owning GORM pool), NewRouterWithQuiz/RegisterQuizRoutes and standard Router.ServeHTTP; constructed exact store→quiz.New(store,store,time.Now)→quizhttp.New.
- Default Wire/NewRouterWithMetrics and Envoy unchanged: Quiz routes remain inactive. Alternate constructor installs exact GET/POST with existing auth middleware and no-store before authentication. Production schema/publication prerequisites are not inferred from test success.
- Focused peer composition review found no findings; subsequent standard ServeHTTP/actual PG smoke additionally passed race/full verification. No designated ChatGPT verdict for this material increment claimed.
-155 owner focused PASS atfb6a8229 applies only page/sign-in/typed expiry, not inherited133/143 acceptance. Normal current-develop successor15505971bfd preserves reviewed Quiz source exactly; no conflicts or merge performed.
- First latest-develop full run failed16 Learning setup tests because local Node25 host localStorage.clear is undefined. Focused16/16 + final773/773 PASS with host WebStorage disabled; no Learning/CI source edits. Codex3 notified in1357644284898.

## Broken or unverified
- SOURCE READY, not MERGED/STAGED/DEMO VERIFIED. Material composition/SQL smoke needs designated exact-head ChatGPT review and applicable green hosted CI; inherited133/143/144 requirements remain.
- Actual contributor/moderator publication demo is blocked: owning Decide rejects every approved decision pending canonical cutover.1277644216284 proposes exact Quiz approval transaction/lock/public pointer/event solution and missing admission/precheck ports to Codex8.
- D01 account/private freshness policy/D06 trusted Judge and actual owning admission remain pending.161 supplies fail-closed Community owner-observation application source, not authority transport or an admission grant.
- No new application env/service/flag, active migration, gateway/event/proto/CI/Platform or production change. Premium remains denied under DSA containment, including staff. Existing unrelated build lint warnings retained.

## Next action
- Finish6.3 hosted CI/designated review; Codex1 allocates/promotes owning schema after lifecycle4/5/6/7 and confirms genuine publication before selecting ProvideQuizHandler + NewRouterWithQuiz in existing provider set/regenerating pinned Wire and coordinating exact gateway routes. No runtime activation until those prerequisites hold.

## Notes for the reviewer
- New source: container/quiz.go/test, http/quiz_routes.go/test, postgres/quiz_http_composition_sql_test.go only. Original adapter/registry/UoW/source bytes remain unchanged. Downstream answered event is durable in the existing Outbox; no Kafka delivery/demo success claimed.
