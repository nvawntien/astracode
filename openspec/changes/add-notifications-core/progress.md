# progress.md — add-notifications-core

## Verified state
- Branch/worktree: `codex1/foundation-reconciliation`, `/tmp/codex1-foundation-reconciliation`; source baseline `c2b0e0744078b91bd71f6f5fa1301cdae13f7222`.
- F01–F09 retain accepted 9/9 source/task evidence at `f437e1b6`; schema2, owning/managed SQL, application/migration image receipts and member evidence remain unchanged. No accepted fixture campaign repeated.
- F-READY is unpublished: `ready_commit`, merge/archive/staging/publication receipts remain null. This checkpoint is evidence-only, not a reconciled source candidate.
- Last inspection: scoped fetch of develop/Foundation succeeded; develop is `9b3c1f7c8d50c3232a1ebafde2b6aee426d8beb6`. The original feature worktree and all member branches are untouched.

## Last session
- Goal: reconcile Foundation against current develop while preserving accepted source, ancestry, migration and observability evidence.
- Read AGENTS, Team Workflow, change artifacts, current PR95/Issue94 coordination and OpenSpec apply instructions; CLI reports 9/9/all_done, which does not waive lifecycle gates.
- Read-only `git merge-tree --write-tree c2b0e0744078b91bd71f6f5fa1301cdae13f7222 9b3c1f7c8d50c3232a1ebafde2b6aee426d8beb6` exits 1 with exactly ten content conflicts; no actual merge or conflicted index was created.
- Conflicts: `infra/azure/lifecycle/{authority.py,kube_rollout.py,package-app.sh,permits.py,release_catalog.py,runtime_secrets.py}`, `infra/kubernetes/overlays/staging/kustomization.yaml`, `infra/kubernetes/tests/check-render.py`, `scripts/release/{build.py,policy.py}`.
- All ten conflicts belong to the gated V3/Platform boundary; no independent non-V3 content conflict exists to resolve. No runtime conflict was resolved by choosing a side.
- Inspection of the unaccepted merge-tree output preserves all 26 Foundation migration/evidence/child-record entries, all 2288 upstream docs/evidence/tools/observability/observability-change entries, and Foundation CI/verify/go.work blobs exactly. This is byte comparison only, not merge validation or source acceptance.
- V3 technical decision `33ddf57a50c85560b220e9945e6bebb4836a4e4d` and independent ChatGPT PASS/V3-R01 resolution are preserved: [actual review](https://github.com/nvawntien/astracode/pull/95#issuecomment-7524615157).

## Broken or unverified
- Shared runtime Apply still needs the actual accountable Platform/release-owner verdict and applicable runtime authority. [Queued owner coordination](https://github.com/nvawntien/astracode/pull/95#issuecomment-7592035991) must not interrupt active Codex4 M0-14 execution.
- Baseline `GOTOOLCHAIN=go1.25.8 make test-quick` and full verification were NOT RUN: existing explicit shared-host build/test hold remains; [standing local authority](https://github.com/nvawntien/astracode/pull/95#issuecomment-7519537848) excludes this shared M0-14 host. This environmental hold is neither a red baseline nor PASS.
- Default installed Go reports `go1.27.0-X:nodwarf5`; required Go1.25.8 must be established before eligible execution. No toolchain download/build, Docker, fixture, lock reservation, SQL or native campaign occurred.
- Exact-head reconciled CI, changed-boundary tests and independent source review remain unperformed; current PR95 is still conflicting. Historical accepted evidence is not new-head CI.

## Next action
- After actual owner verdict/runtime authority, implement the existing V3 reconciliation; preserve historical V1/V2 receipts, exact owner maps, genuine same-map V3 fallback, fourth-owner bootstrap proof and forward-required partial-migration recovery.
- Include the required negative where requested legacy candidate/fallback each have three owners but actual retained targets have four; matching requested maps alone must not admit rollback.
- After host eligibility, establish Go1.25.8, run baseline, reconcile, verify quick/full and applicable boundary checks, obtain independent review and exact-source hosted CI. Preserve accepted unchanged SQL/native receipts.
- Then follow genuine protected review/merge, disabled staging with separate authority, official archive and postmerge publication gates before publishing F-READY. No deployment or production action is authorized here.
- Do not touch member implementation/accounting, active migrations/catalog pins, canonical specs, protected executor transition or Codex4's active worktree.

## Notes for the reviewer
- All nine task checkboxes and shared lifecycle records remain unchanged; prior progress/evidence is retained in Git at `c2b0e074` and its accepted ancestors.
- Existing C06 focused PASS `47c4d154`, typed Core correction `22155be3`, member SQL receipts and narrow native/selector handoffs remain preserved; no duplicate review/execution is requested for unchanged bytes.
