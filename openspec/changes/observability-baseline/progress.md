# progress.md — observability-baseline

## Verified state
- Branch/worktree — feature/observability-baseline, /home/vantien/Projects/go/go-judge-system; PR #84 remains draft.
- T2-02 db6dce9; Task 3.1 96b979c / e8807f6; Task 4.1 76d8332: hosted 19 success/3 intentional skips each.
- Last full `GOTOOLCHAIN=go1.25.8 make test` PASS; module/vet/race/website/configuration checks included.
- Partial Task 5.1: lifecycle 74 PASS; release 40 PASS; native ext4/loop storage 21 PASS.
- S2/S3 strict schemas: 175 resources/17 images each PASS; final Alloy parser PASS.
- Mocked Terraform 11 PASS; host unit 11 PASS; App/Judge cloud-init schemas PASS; no Azure provider operation.
- Frozen contracts/wire PASS; strict OpenSpec 12/12; artifact checks and diff PASS.
- Tasks done — 1.1, 2.1, 2.2 (T2-02 resolved), 3.1, 4.1; overall 5/8.
- Evidence — docs/evidence/m0-14-task-5-1-incomplete.md and result folder; prior evidence/reviews preserved.

## Last session
- Explicit Apply under consolidated offline authority; corrected T2-02, completed Tasks 3.1 and 4.1 sequentially.
- Drafted four-component manifests, operator scope, retained storage, exact v2 inventories and compatible-reader dispatch.
- Verified actual ENOSPC/parent containment and historical v1 receipt compatibility; built locked local Grafana OCI.
- Native diagnostics exposed tolerations, fractional permit expiry, API Service DNAT and duplicate service stream fields.
- Corrected draft configuration/parser and expiry regression; final native mapping/enforcement rerun is not passed.

## Broken or unverified
- BLOCKED Task 5.1: native Alloy Deployment generation 2 remained observedGeneration 1 after configuration update.
- Disposable nodes also reported orphaned-cgroup cleanup errors; causal explanation unresolved; native fixture stopped.
- No accepted 30-minute resource/query fixture, native full negative-policy suite or authenticated operator browser acceptance.
- Host installer, protected-main maintenance package, coordinated unmount and rollback integration remain incomplete.
- Native diagnostic harness now requires explicit diagnostic opt-in/private cgroups; this revision has not been rerun.
- New partial checkpoint needs exact-head hosted readback; neither successful CI nor this self-check is Gate 2 approval.
- Existing warnings and all M0-13 failed/deferred obligations remain unchanged; no Task 6.1/6.2 completion claimed.

## Next action
- Resolve native fixture isolation/reconciliation, then finish every Task 5.1 criterion before ticking it or starting 6.1.
- Subsequently complete 6.1 matrix/docs/maintenance/review handoff and prepare the exact 6.2 operational runbook.
- Do not touch protected main, merge, publish, enable ingress/pipeline flags, start VMs or perform Azure operations.

## Notes for the reviewer
- Provisional limits/locks and the 4 GiB hard boundary are unchanged; offline proof is distinct from live S2.
- Independent Gate 2, maintenance/merge/publication and separate operational authorizations remain mandatory.
