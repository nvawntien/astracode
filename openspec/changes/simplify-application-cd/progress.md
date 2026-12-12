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

## Bounded PR206 outbox marker integration checkpoint
- Candidate source preserves PR206 commit `a0c7b51f87d014ebb4bb9fc07a8f4c1d7d2731bb` as first parent and uses actual fetched develop `cff795df792ef5da509bf35c2fad01ccd2144cb0` as second parent. Final tree intentionally selects develop plus the exact PR206 `pkg/outbox/process_linux_test.go` blob; no old feature-branch runtime, README, workflow or unrelated OpenSpec files are carried.
- Go1.25.8 focused race checks passed on PR206 source and on develop with a temporary overlay of that unchanged test file: marker publication, parent death/reaping and capacity/cancellation/shutdown each `-count=10`; parent death/reaping additionally `-count=30`; `go vet ./outbox` passed on both snapshots. Historical failure evidence remains retained.
- Contest workflow review: `.github/workflows/contest.yml` is path-filtered to itself and `services/contest/**`; isolated SQL campaign scripts require an explicitly enabled GitHub-hosted fixture and exact clean source SHA. The frozen `scheduler-source-sha256.txt` remains unchanged: its process-test entry matches develop’s prior test blob and therefore no longer matches this candidate. The campaign scripts print source hashes after their hosted-fixture gate; no ordinary-CI validator was found that compares this inventory. No Contest or release validator was weakened or skipped.
