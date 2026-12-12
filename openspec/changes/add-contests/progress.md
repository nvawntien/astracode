# add-contests progress — owning Contest participation

## Verified state
- Submit/priority PR167 exact637c70cb895d45646b6eb235dc8842bbc3a4a74e; parent157326823a4 includes140233d98cb/1364f8a3e3c. Normal developc1d7dba4 integration in bb2b6c8c.
- Tasks6.1–6.3/7.1–7.2 implemented as owning source. Full native/browser/runtime and scheduler acceptance remain open.
- Existing POST plus strict paired Contest UUIDs dispatches existing Operations/atomic writer; durable retries preserve submission/attempt/admission/request hash.
- Committed original admission+exact request hash+original AttemptID select one saved Contest topic. Practice/admin rejudge remain Normal. Bounded FIFO reads100/lane dispatch100 at75:25 with borrowing.
- Existing boot composition connects Operations/finalizer/real attempts/shared judged store/registry and atomic result path. No second writer/queue/sandbox/relay.
- Problem owns GET /api/v1/contests/{contest_id}/problems/{problem_id}/statement. Current verified-username Auth correlation and fresh Contest authority are mandatory on every read.
- Registered-from-start/noexpiry policy matches163eb910f73. Reservation revision/window/member/claim/DSA/deletion checks precede existing safe projection. No official testcase/author/private data; practice remains contained.
- Router uses existing verified middleware; no-store precedes guards, unconfigured native authority returns503; boot binding cannot replace registered routes.

## Evidence
- Go1.25.8 Problem/Submission tests/race/vet PASS; real Operations→wrapper→HTTP 400/403/409/503 and deadline/cancellation regressions PASS.
- Actual TestContestStatementPostgres13scenarios PASS0.13s: postend, current restrictions, privacy/practice containment, mutation after lock wait. PG15.6/Goose3.30/schema2/nonowner fixture7s; removal verified.
- Actual TestJudgePriorityPostgres7groups plus nested request-hash corruption PASS; actual rollback/retry/admin/practice/backlog fairness. Restricted schema1+candidate fixture9s; removal verified.
- Integrated root make test PASS770website/35files/build/33strict after current develop merge. NODE_OPTIONS=--no-experimental-webstorage corrects local Node25 WebStorage only.
- Peer review denial-status and no-store findings fixed and fresh focused race checks PASS. No designated ChatGPT verdict claimed for new source.

## Remaining dependencies
- PR153 merged b294a1d8 under explicit exact PASS. PR157 owned exact PASS recorded;136/140 inherited reviews and compatible parent order remain mandatory.
- Codex1 owns authenticated native mappings/ACLs, Problem reservation→Submission operation→finalization Goose promotion/version/grants, shared Outbox catalog/schema/runner and actual transport bounds.
- Codex1 owns shared Worker/RunCode75:25 scheduler/config/group; Codex2 owns topics6partitions/replication1/common DLT/ACLs, compatible-consumer-first rollout and aggregate budget.
- Statement native maps163 ObservedAt→EvaluatedAt, ContestEndsAt→EndsAt, preserves int64/timestamps and nil AccessExpiresAt. No permissive client/credential substitute.
- No producer activation, cloud operations, actual Contest browser/rating demo, queue p50/p95/p99 or performance acceptance claimed. S2 power/runtime is not assumed; owner inventory94/7644448093.

## Next
- Publish focused statement source, exact review requests and concrete129 handoff; owners compose real native/schema/worker integration.
- Broad3.x/6.4/6.5/7.3 runtime/measurement tasks remain open. No S3, benchmark campaign, duplicate progress projection or new framework.
