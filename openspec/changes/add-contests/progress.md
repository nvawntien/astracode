# add-contests progress — owning Submit and judging lanes

## Verified state
- Branch codex8/contest-participation; parent157326823a4 includes140233d98cb/1364f8a3e3c. Normal developc1d7dba4 merge preserved in bb2b6c8c.
- Tasks6.1/6.3/7.1/7.2 implemented as source composition; native/runtime activation remains incomplete. Statement source is a separate following increment.
- Existing POST fields plus presence-sensitive paired Contest UUIDs; no malformed/partial/null fallback to practice.
- Existing Operations/atomic writer/attempts/Outbox reused; known authority denials preserved, deadlines/outages fail closed.
- Original committed admission + exact request hash + original AttemptID select one persisted Contest topic. Practice/admin rejudge remain Normal.
- Bounded existing Outbox selection reads <=100 per lane, dispatches100 at75:25 with borrowing; partial-index candidate requires owning migration promotion.
- Explicit boot opt-in composes real repositories, Operations, finalizer and existing atomic judged publisher/store/registry/attempt repository; default practice graph is unchanged.

## Evidence
- Go1.25.8 Problem/Submission module tests, race and vet PASS; focused real Operations→wrapper→HTTP denial/deadline/cancellation regressions PASS.
- Actual TestJudgePriorityPostgres7 top-level groups plus nested source/language/hash corruption cases PASS; PG15.6/official Goose3.30.0/nonowner fixture,9s lifecycle and removal verified.
- SQL covers rollback after real Outbox write, durable original retry, foreign/incomplete association, admin rejudge, practice and bounded backlog/retry fairness. Authority inputs are controlled substitutes, not live Contest.
- Combined worktree root make test PASS764website/build/31strict before latest accepted-develop integration; postmerge full verification running. NODE_OPTIONS=--no-experimental-webstorage corrects local Node25 host WebStorage only.
- Independent peer review found denial status and statement middleware cache defects; fixes and focused regressions pass. This is not designated ChatGPT approval.

## Remaining dependencies
- PR153 merged b294a1d8 under explicit exact-head PASS. PR157 owned exact PASS recorded; inherited136/140 still require designated review and compatible parent order.
- Codex1 owns authenticated native DTOs/method ACLs, official Problem reservation→Submission operation→finalization migrations/grants, shared Outbox schema/catalog/runner and final transport bounds.
- Codex1 owns shared75/25 Worker/RunCode scheduler and final config/group seam; Codex2 owns unused Contest topic6partitions/replication1, existing common DLT/ACLs and consumer-before-producer rollout/resource budget.
- No producer activation, staging operation, full browser/runtime Contest acceptance, queue latency measurement or performance PASS claimed. Existing S2 inventory is94/7644448093; power/runtime is not assumed.

## Next
- Publish focused owning source/review handoffs in129, finish separate safe-statement increment and actual native/runtime composition with owners.
- Existing broad3.x/6.4/6.5/7.3 journey and measurement tasks remain open; no new pipeline/framework or S3 work.
