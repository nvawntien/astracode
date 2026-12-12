# progress.md — simplify-application-cd

## Verified state
- Branch/worktree: feat/staging-notification-gateway / codex2-notification-gateway. Tasks1–5 implemented; production runtime promotion and remaining closeout6/7 not claimed complete.
- M0-14 Task6.2 actual PASS/8of8; closeout192 reviewed3f30060d/17green merged e3767ad6. Do not reopen monitoring.
- Sourcecd01531e publication48947257161→staging9839ce5c actually verified: private Notification1/1/schema3/verified PostgreSQL TLS/restricted role/dedicated mTLS health; Redis scoped GET/write-token-scan-admin denial, retained fixture and same PVC9539dfd7 through native Recreate. Four actual monitoring init/approved pins match published migration13540263.
- Acceptance receiptsha256:f230342e5331734d051048c21e79a2a4322938af9efd8a81cfa31a7793fa442d; native backend imageb18311cd. Gateway/frontend not yet staged.
- Quick baseline PASS; full make test PASS (Go/race/vet,915frontend tests/48files/build,strict39/39). Four new native gateway/publication regressions,20existing GitOps/V3 checks, accepted route/14expiry lexical cases and real native admission/RBAC PASS.

## Last session
- Selected the existing accepted generator output only in S2's native ConfigMap; added dedicated read-only upstream CA/client mounts to Envoy and exact approved template; restricted8084egress.
- Publisher binds both selected and default existing Envoy log identities. Native Envoy wave1 follows backend wave0; core50routes/default/S3 remain unchanged. No schema, owning runtime, auth contract, producer or frontend change.
- Added focused tests to existing required Deployment script checks. Existing native publication/App boundary, digest/stale/path guards, pruning disabled and production manual remain unchanged.
- Previously demonstrated native forward rollout and schema-compatible Git-revert/restore remain accepted. No canonical-A/schema downgrade or repeated rollback campaign.

## Broken or unverified
- Latest sourcee3767ad6 selected74fc5daa; current Argo migration failed quiescence because previous Pods did not terminate within120s. Actual node/Pod diagnosis in progress; no gate bypass or unsafe retry. Previously verified backend is not a claim of current health during that failed rollout.
- Gateway increment needs exact-head review/required CI/merge/actual upstream and ticket/SSE smoke before frontend opt-in.
- Intermittent SMTP parent_SIGKILL /proc ESRCH defect remains Codex9-owned in107; succeeding unrelated publication does not resolve it. External Email remains off.
- Learning/Contest official migrations/native enrollment and actual authorities remain with Codex1/feature owners. Owners have resumed; no ownership transfer.
- Production destination/tag runtime acceptance remains incomplete; no production release. S3 deferred.

## Next action
- Diagnose current retained native rollout and restore normal reconciliation safely; obtain focused gateway review and deliver through existing publication/Argo path.
- After actual gateway readiness coordinate Codex3 frontend activation and real journeys; consume Codex1 Learning reading-only independently.
- Do not touch owning business source/migrations, production release, retained resources or accepted monitoring evidence.
