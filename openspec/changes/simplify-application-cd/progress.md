# progress.md — simplify-application-cd

## Verified state
- Branch/worktree: build/notification-smtp-helper / codex2-smtp-helper, based onf007d668. Existing tasks1–5 implemented; production/tag runtime acceptance6 and remaining closeout7 not falsely completed.
- M0-14 Task6.2 actual PASS/8of8; reviewed192 merged e3767ad6. Monitoring remains closed.
- Previous sourcecd01531e/receiptf230342e/staging9839ce5c actual private Notification1/1/schema3/mTLS/Redis read-only boundary and retained PVC/AOF fixture verified; current e3767ad6 rollout failed closed before migration.

## Last session
- Package the existing accepted cmd/smtp-attempt into /out/smtp-attempt with identical static/reproducible Go flags. Existing /out→/app copy and non-root runtime/CA/entrypoint remain unchanged. No event assets, owning code/config/secrets/schema or feature flags edited; external Email remains off.
- Actual Docker build PASS; local image142c7758, USER65532:65532. The packaged /app/smtp-attempt executes with networknone/read-only/capabilities dropped and rejects empty unfenced stdin (exit1/no output). No SMTP server/recipient contacted. Native image publication/deployment not claimed for this packaging increment.
- Actual both retained nodes Ready; core scaled0 by migration Job, but old Notification ReplicaSet stayed1. Live unchanged ReplicaSet0 dry-run denied by astracode-workloads-notification-service: containers differ from newly approved image.
- Existing narrow unchanged-replicaset-retirement condition covered every native workload except Notification. Add only its name; unchanged owner/labels/template/selector/minReadySeconds and non-increasing replicas remain mandatory. New Pods, scale-up and changed bytes still require exact current approved template.
- Add real native admission regression for Notification image advancement: old unchanged ReplicaSet may retire; old Pod creation, scale-up, changed image and changed owner remain denied. S3 has no Notification binding and stays inactive.
- Native automatic Sync temporarily paused for operational recovery; Git-revert467bdcea selects previous actually verified cd01531e artifacts with schemas unchanged. No forced deletion, schema downgrade or admission bypass.
- Gateway193 exact92db3d2d ChatGPT PASS/all17required green, merged bd08a57d. Full915frontend/build/Go/race/vet/strict39 and focused native admission/profile tests PASS. Actual gateway rollout follows corrected retirement; frontend remains off.

## Broken or unverified
- Native old-policy regression reproduces the exact live container-template denial. Corrected native admission/RBAC PASS, including old-Pod/scale-up/image/owner denials. 197 exact3e0e1d7c ChatGPT PASS/all required and Foundation CI SUCCESS mergedf007d668; corrected immutable publication48966271677 is pending.
- Compatible Git-revert467bdcea Sync succeeded; actual website HTTP200 restored. Actual all six app replicas1/1, owning schemas Auth2/Problem2/Submission1/Notification3, retained target/history, zero fences and verified TLS PASS. Automatic Sync remains temporarily paused until corrected desired state is available.
- An initial local disposable API fixture hit etcd timeout during resumed-agent load; retained as harness failure. A subsequent fixture exposed a missing app label in the new test setup, corrected without changing runtime policy; neither is claimed as the intended regression.
- Codex9 owns intermittent SMTP parent-SIGKILL/proc disappearance test. Successful unrelated publication is not resolution; external Email off.
- Production manual/unreleased;S3 deferred. Feature migrations/consumers/producers remain with resumed owning agents.

## Next action
- Follow corrected f007d668 publication/desired state, fresh schema/fence readback, actual retirement/quiescence/Goose/Ready and automatic Sync restoration. Review helper packaging independently; no source-only runtime acceptance.
- Finish193 accepted gateway deployment then coordinate Codex3 frontend; consume Codex1 official Learning enrollment independently.
- Do not touch owning business source/migrations, retained storage, production release or accepted monitoring evidence.

## S2 Membership gateway source checkpoint
- Actual fetched developcff795df; private three-account operational verification is complete (normal public API and Chromium logins/roles), source remains stagedc9cebfef. No password or session data belongs in this record.
- Consume the existing NON-BREAKING add-premium-entitlement contract and accepted Auth schema2/native handlers. Select exactly its five routes in S2's existing Notification profile; preserve dedicated Notification mTLS, strict single-credential JWT/session checks and default/S3 bootstraps byte-for-byte. Strip caller premium headers and propagate only the bounded valid verified string on protected routes. No Auth implementation, schema, entitlement policy, UI, other environment or production activation is changed.
- Deterministic generator/profile, actual pinned Envoy premium/header/routing regressions and S2/S3 renders PASS. Full Go1.25.8/Node22 make test PASS (915 frontend tests, strict40/40). Initial Node25 browser-storage compatibility failure is retained separately; no failed security or business assertion was suppressed.
- Required independent exact-head source review/CI and compatible PR placement remain pending. No new PR opened; existing C2 Platform implementation PRs are merged, while206 is isolated test correction and208/209 have different owning correction scopes. Actual public Membership still404 until immutable publication and native Argo reconciliation. Dedicated Premium30day grant/audit/login/browser remain unverified and do not block the three working accounts. Production manual/unreleased;S3/AIdeferred.
