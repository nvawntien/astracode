# Integration acceptance and release decisions

Checkpoint: 2026-12-10; I05–I07 coordination evidence, not task completion or an executable release receipt.
The [integration queue](https://github.com/nvawntien/astracode/issues/94#issuecomment-7592111900) tracks logical
owners without transferring member or human accountability. Source before this documentation increment is
`f16a452633d67e4b9405aeecbde854234a1548ec`; no child implementation is newly assembled here.

## Actual verification boundary

Accepted inert runtime `adbf4bba638d35bacb172f38667f3045c4fb24ec` retains the independent
[focused PASS](https://github.com/nvawntien/astracode/pull/112#issuecomment-7548835505).
[CI48304548451](https://github.com/nvawntien/astracode/actions/runs/48304548451) actually tested merge
`ea374e62fdb03ebaabebfd36c914c38df8187689` of f16a4526 into
`596f65f87255a6c98dd5faaa9c767a42d0668b3f`. Twenty CI successes plus the separate
[OpenSpec success](https://github.com/nvawntien/astracode/actions/runs/48304548361) are retained.
Three conditional release checks were skipped. This is neither current-develop acceptance nor combined child E2E.

| Task | Existing evidence | Missing acceptance |
|---|---|---|
| I01 | Inert bindings, typed-nil rejection, health-only/default-off tests | Reviewed feature handoffs and actual container/DI/config composition |
| I02 | Dormant Directory/email eligibility source and unit evidence | Owning SQL, approved migration/catalog/grants, private security and reserved capacity |
| I03 | Shared Auth/Core source and deterministic authorization tests | Public-route/Header/AppShell composition and real browser/session acceptance |
| I04 | Deterministic transaction/frontier/Actor/ticket compatibility | Combined SQL/Kafka/SMTP/Auth/frontend concurrency, recovery and replica/session acceptance |
| I05 | Owner-specific immutable source and dependency queue | Actual producer/server, security, deadline and capacity evidence |
| I06 | Sole REST draft and approved pre-merge accounting | Composed API/examples/errors/authorization evidence and reviewed publication/runbook package |
| I07 | Existing technical reviews and development CI | I01–I06 acceptance, final combined-source independent review and Gate2 packet |

Vitest is not real browser acceptance. Generic PostgreSQL CI is not owning feature/candidate SQL acceptance.
The current tree has no real browser harness. No local quick/full, Go build, Docker/lock/capacity preflight,
SQL/Kafka/SMTP or browser resource run occurred in this checkpoint under the shared-host hold.

## Dependency decisions

The [Contest technical decision](https://github.com/nvawntien/astracode/issues/94#issuecomment-7592166999)
accepts only `pkg/outbox/` at `3ce3892b413344bd6d76ca0122c281afe1d70165`, subtree
`478e59e24495a9045f227c9cb617f534cebc4768`, after Codex5 owning-bridge concurrence. Registry
`contest-notification-v1`, producer/kind `contest`, source `astracode/contest-service`, destination
`astracode.contest.events`, lane `contest-lifecycle.v1` and UUID contest key preserve the accepted cohort.
All four lifecycle metadata rows share the lane; this adds no authority for additional transitions.
Caller-owned same-transaction enqueue, rollback on every error, stable recovery identity and business-before-stream
lock order remain mandatory. Transaction-local 2s lock/3s statement limits require owning compatibility tests.
Fixture SQL is not a migration. Bounded producer Apply, owning allocation and actual bridge tests remain open.

Notification active schema remains 2. Coordination's exported 00003 is an unapplied candidate with no accepted
schema3 catalog fingerprint. Auth Directory candidate numbering is not an active Auth allocation. Preserve released
SQL; recheck actual owning histories and allocate/promote only through the existing owner-reviewed path.

## Controlled SQL decision

The [actual hosted replacement decision](https://github.com/nvawntien/astracode/pull/104#issuecomment-7592073514)
supersedes both old local grants; do not execute either local route. It binds original coordination source
`ad1259589eebe443fd6405c6d4d68b44ffafaae5` and Directory source
`aae00850ccc897f1bd4e698d7bfc9d21af62826e` to the specified hosted environment and limits.
[QA-CAMPAIGN-01](https://github.com/nvawntien/astracode/pull/112#issuecomment-7592074520) blocks execution:
the current controller can miss compiler descendants during independent cleanup. Codex7 owns the isolated
controller/regression correction; Codex2 adopts, Codex10 re-reviews, and the actual owner must bind any changed
workflow hash before execution. Frozen fixture/supervisor bytes and input manifests must remain unchanged.

Coordination executes first, exactly once with all five actual groups and no skips. Preserve diagnostics,
independently verify process/container/lock cleanup, and advance the explicit promotion/scoped Member3 handoff
decision. Directory then requires its separate eligible invocation and actual successful predecessor evidence.
Neither SQL PASS automatically promotes migrations, starts a listener or completes member tasks.

## Staging, archive and production decisions

Current decision: **not ready for staging execution or production activation**. Foundation V3/Platform acceptance
and F-READY remain open; SMTP retains its independent lifecycle. Shared I03 composition needs actual bounded/full
source approval rather than inference from the earlier Auth-only exception.

GOV-01 permits reviewed disabled child merges before archives and one approved immutable staged assembly with
evidence separately mapped to actual child scenarios. Foundation/SMTP independent staging, resource authorization,
protected review and feature security remain mandatory. The eventual operator packet must pin final combined source,
tested merge/base, image digests, owning migration targets/catalogs, flags, actual scenario selectors, resource bounds,
cleanup checks and a reviewed recovery release. Do not fabricate hashes or reuse evidence for changed boundaries.

After genuine staged acceptance, publish the single reviewed canonical REST revision before official archive.
Archive children in dependency order with mapped receipts and verify each canonical delta/postmerge result.
Request production execution separately against the accepted immutable release, exact migration/activation operations,
operator identity/window and reviewed recovery plan. Unproven capabilities stay disabled. No deployment, tag,
production configuration, protected merge, staging, archive or activation is authorized or executed by this document.
All seven I task checkboxes remain unchecked.
