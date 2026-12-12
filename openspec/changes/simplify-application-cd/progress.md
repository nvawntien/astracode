# progress.md — simplify-application-cd

## Verified state
- Branch/worktree: fix/notification-native-retirement / codex2-notification-retirement, based on74fc5daa. Existing tasks1–5 implemented; production/tag runtime acceptance6 and remaining closeout7 not falsely completed.
- M0-14 Task6.2 actual PASS/8of8; reviewed192 merged e3767ad6. Monitoring remains closed.
- Previous sourcecd01531e/receiptf230342e/staging9839ce5c actual private Notification1/1/schema3/mTLS/Redis read-only boundary and retained PVC/AOF fixture verified; current e3767ad6 rollout failed closed before migration.

## Last session
- Actual both retained nodes Ready; core scaled0 by migration Job, but old Notification ReplicaSet stayed1. Live unchanged ReplicaSet0 dry-run denied by astracode-workloads-notification-service: containers differ from newly approved image.
- Existing narrow unchanged-replicaset-retirement condition covered every native workload except Notification. Add only its name; unchanged owner/labels/template/selector/minReadySeconds and non-increasing replicas remain mandatory. New Pods, scale-up and changed bytes still require exact current approved template.
- Add real native admission regression for Notification image advancement: old unchanged ReplicaSet may retire; old Pod creation, scale-up, changed image and changed owner remain denied. S3 has no Notification binding and stays inactive.
- Native automatic Sync temporarily paused for operational recovery; Git-revert467bdcea selects previous actually verified cd01531e artifacts with schemas unchanged. No forced deletion, schema downgrade or admission bypass.
- Gateway193 exact92db3d2d ChatGPT PASS/all17required green, merged bd08a57d. Full915frontend/build/Go/race/vet/strict39 and focused native admission/profile tests PASS. Actual gateway rollout follows corrected retirement; frontend remains off.

## Broken or unverified
- Native old-policy regression reproduces the exact live container-template denial. Corrected native admission/RBAC PASS, including old-Pod/scale-up/image/owner denials. Correction exact-head review/requiredCI/merge remains pending; current accepted gateway source is integrated without source changes.
- Compatible Git-revert467bdcea Sync succeeded; actual website HTTP200 restored. Actual all six app replicas1/1, owning schemas Auth2/Problem2/Submission1/Notification3, retained target/history, zero fences and verified TLS PASS. Automatic Sync remains temporarily paused until corrected desired state is available.
- An initial local disposable API fixture hit etcd timeout during resumed-agent load; retained as harness failure. A subsequent fixture exposed a missing app label in the new test setup, corrected without changing runtime policy; neither is claimed as the intended regression.
- Codex9 owns intermittent SMTP parent-SIGKILL/proc disappearance test. Successful unrelated publication is not resolution; external Email off.
- Production manual/unreleased;S3 deferred. Feature migrations/consumers/producers remain with resumed owning agents.

## Next action
- Verify old-policy regression and corrected native admission; reviewed/green correction merge, actual latest rollout and automatic Sync restoration.
- Finish193 accepted gateway deployment then coordinate Codex3 frontend; consume Codex1 official Learning enrollment independently.
- Do not touch owning business source/migrations, retained storage, production release or accepted monitoring evidence.
