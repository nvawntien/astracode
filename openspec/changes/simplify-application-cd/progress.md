# progress.md — simplify-application-cd

## Verified deployment and recovery
- PR130 reviewed818238f6 PASS/green CI, merged589a2ca1. R01 verified first-install Notification absence and fail-closed migration fences remain accepted. PR149 reviewedf7c49967 PASS/22green, merged4995517b; non-root packaged import smoke fixed.
- PR146 original workflows reviewed797da5c5 PASS. Narrow main CI compatibility job ran real15edge tests; all17required checks48832939667 passed. Owner explicitly authorized this main-only exception; merged50cdf256. Main/history protections unchanged; production not released.
- Canonical publication48829641254 SUCCESS; source4995517b, bundle sha256:5815f9e51f08843c3114ea6d429dabc1a3dc47cabea05fea6d9bf96301464e58. Protected updater48835522876 SUCCESS, staging-only botcommitfc5aa179 selects18 immutable images; no recursive publication.
- First native Goose migration succeeded: auth2/problem2/submission1/notification3. TLS-first retained Notification control bootstrap, no database reset. Migration control libpq file corrected to key=value without changing credential values; certificate verification/fences preserved.
- Argo native background hook deletion avoids forbidden foreground finalizer updates against old completed templates. Pruning remains off. Six historical generated ConfigMaps retained with IgnoreExtraneous; no data deletion or admission weakening.
- On2026-12-12 resume both VMs actually deallocated. Budget15.54/80USD, alerts enabled. Started both through existing authority; Argo recovered Synced/Healthy/Succeeded, no bootstrap override or legacy ceremony. Website/public problems200, unauthenticated profile401, anonymous Argo API401. Post-start detailed image/database readback pending command completion.
- Dashboard https://staging.astracode.app/argocd/ uses scoped deployer, trusted TLS, no anonymous/admin/exec. Private password remains outside Git. Legacy guest managers boot-skipped; direct staging CD and obsolete reconciliation workflows disabled.

## Security and infrastructure retained
- R02 Environment-only protected App authentication48827365246 SUCCESS; repository private-key copy deleted, feature-ref48825507829 skipped credentials. Branch restrictions/main/history unchanged. App commits only staging GitOps paths, non-force push, validates publication/source/receipt before token.
- S2 schedules disabled, public App443 only; management/backend/Judge restrictions preserved. State33→35 retained lineage14a6c272-6513-9dc7-89b0-e8b6f8b756da/all IDs; replacement plan rejected, prevent_destroy/Entra/native leases remain. No S3 operations.
- Notification632bfca7 and Platform118/122/123 histories preserved. Codex1 owns Notification/contracts/migrations; source review in PRs, coordination issue94. Resumed owners retain their work.

## Current correction and verification
- Branch fix/argocd-hook-deletion preserves three previous uncommitted edits. Explicit automatic Sync enabled, native background hook deletion and ConfigMap retention annotations are reconciled into source plus essential operating docs.
- Rendered resource comparison: only ConfigMap compare annotation differs; images, Pod specs, security and configuration data unchanged. Focused GitOps/V3 tests13 PASS; native admission/RBAC fixture PASS; strict OpenSpec PASS. Prior full make test and hosted publisher CI passed; no application source changed in this correction.

## Remaining acceptance
- Focused exact-head ChatGPT review/required CI, merge correction, then verify second automatic publication/deployment and schema-compatible Git-revert rollback. Never rollback schemas2/2/1/3 to canonical-A images1/1/1.
- Production manual GitOps definitions exist but S1 VM inventory empty; destination/tag promotion runtime acceptance not complete. No premature production release. S3 deferred until features/production finish.

##2026-12-12 operational continuation
- PR152 exact512ed172 owner-supplied ChatGPT PASS/17required green; conflict-free merge79062a97. Learning canonical publication48927646420/updater48928541442 selecteda7a3aecb; native forward Sync succeeded and services healthy. Subsequent79062a97 publication48928760983/updater48929775822 also succeeded; later feature revisions may supersede normally.
- Compatible Git revert24e77ce6268fe1af87bdfcd49485b288a1d493c1 on ops/verify-compatible-gitops-rollback reverted only botcommita6f13aaf. Native automatic Sync paused, exact revert SHA manually Synced. Actual18pins returned to accepted4995517b; all core services Ready, schemas2/2/1/3/retained target/TLS unchanged and fences0. Website200. Native Sync requested develop again and automatic Sync restored enabled=true/prune=false; feature publication continued without a deployment race.
- M0-14 readback found monitoring replicas0, retained4GiB ext4 mounted and empty Grafana/operator Secrets. Healthy scaled-zero resources are not live monitoring acceptance. New native monitoring source uses original images/PVCs/limits, rootless filesystem-binding init and exact init admission, authenticated Grafana subpath and private bootstrap. Native admission/RBAC (including removed/altered storage init rejection), four actual filesystem-check cases and strict OpenSpec PASS. Actual protected bootstrap verified retained storage and prepared identity/login Secrets without resetting data. Source review/CI/deployed observations remain pending; Task6.2 stays open. No old session machinery is revived.
