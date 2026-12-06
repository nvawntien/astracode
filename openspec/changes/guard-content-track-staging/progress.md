# progress.md — guard-content-track-staging

## Verified state
- Branch feature/guard-content-track-staging; reviewed base eff1bd491e5ac03d76248430652f09997cba9dbc; latest origin/develop 0855e6bb8cf66af1484294952048c0170c427dc7 (documentation/contracts only since reviewed base; not merged here). Independent Gate 1 Round 2 PASS at b6ff087e62ec6b259e2d0eca2315df980a46f804 accepted by Orchestrator; seven pre-merge tasks authorized, three operational tasks remain separate.
- 0/10 complete (0/7 pre-merge); task 1.1 partially verified but STOP on missing guest authority attestation. No unsafe keeper implementation or Gate 2 readiness claimed.
- PASS: Go1.25.8 quick/full make test; make test-db four required suites without skips + 12 inventory cases; managed normal/partial/capability PostgreSQL suites; 65 offline lifecycle tests; formal 33 shapes, strict change/all OpenSpec and whitespace. These baseline/prerequisite results do not complete candidate implementation.

## Last session
- Recorded Gate 1 approval and canonical tuple digest-only public approval transport; full tuple and current-source/actor/anti-replay checks remain private and mandatory. Formal schemas/33 shapes pass.
- Refreshed #84 51a53b8af2f743f02a07e081c47284faef8dd723 (advanced), #88 269e27ca119dee256f92bd31fc68041ccc472cb4 (merged/archived upstream), #89 f0d191aeb74f118ba9f61dafdff358164c10d306. Inspected substantial lifecycle overlap and posted interface coordination on #84; no imports/other worktree changes.
- Existing managed fixture initially failed stale version-1 assertions after ProblemVersion 2. Corrected expected owning versions/histories from package metadata, preserved refusal/ownership/recovery checks, added unique fixture-image CLI option.
- Real isolated PostgreSQL capability tests PASS owning read-only access, service NOLOGIN/new-connection denial, old-session termination, SHARE-lock DML exclusion, durable freeze after keeper connection loss and unchanged policy restoration. Source-managed normal/partial recovery suites PASS. These are not guest or candidate-keeper proofs.
- S3 exact scope, schedules, >12h actual daily off-time and independent emergency read/deallocate authority verified. First App start exceeded 150s; both nodes cleaned. Orchestrator authorized one controlled retry; no conflicting operation before it, same limit and cleanup reserve preserved.
- Controlled retry exceeded 150s; both cleaned by 12:42. Orchestrator separately approved one exact-bound diagnostic start at 13:05:42. App still Updating/no agent through 121s; Judge ready by 61s. App exceeded 150s; no guest probe. Cleanup 13:08:12; both deallocated by 13:08:49; terminal events verified 13:11. No further start authorized.
- Read-only boot/CPU/network/resource-health diagnostics retained privately, without a root-cause/guest-readiness claim. First diagnostic cleanup check STOP on delayed terminal evidence; final reconciliation PASS. Hosted CI/OpenSpec at a2d280e PASS. No native workload window opened, candidate installed, database mutated or release activated. Initial schedule-list parser omission fixed before any start; evidence preserved.

## Broken or unverified
- Task 1.1 STOP: existing guest bootstrap authority to the exact PostgreSQL/owning targets and freeze/lock/session control remains unverified. No permission denial observed; startup deadline prevented the attestation. Disposable evidence cannot replace it.
- App provisioning/guest-agent path needs existing Azure/operator investigation using private correlation/serial evidence before a specific repair. No safe repair identified from allowed reads; preserve 150s, off-time/cost/end and no automatic additional start. Protected existing-path authority attestation remains an alternative.
- No candidate inventory keeper, approval engine, process barrier or effective Redis application implemented/installed; tasks 1.2–3.2 blocked behind the approved prerequisite. No Gate 2 review request for incomplete implementation.
- S3/S2 approved deadlines unchanged; public evidence sanitized, all private operational artifacts outside Git. No production/premium activation, publication, merge, deploy or archive.

## Next action
- Escalate the exact App preflight blocker with safe deallocation evidence; await the smallest Orchestrator decision/attestation before resuming task 1.1 and the remaining seven-task implementation scope.

## Notes for reviewer
- Local logs: /tmp/m103-apply-baseline.log, /tmp/m103-authority-build.log, /tmp/m103-authority-fence.log (initial stale assertion), /tmp/m103-authority-final.log, /tmp/m103-apply-partial-full.log, /tmp/m103-apply-partial-db.log. Protected real operational evidence is not committed.
