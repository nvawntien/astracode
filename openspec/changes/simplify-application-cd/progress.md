# progress.md — simplify-application-cd

## Verified state
- Dedicated branch feature/simplify-application-cd from develop9b3c1f7c; tasks1–3 complete with actual cloud readback.
- Notification handoff issue94:7623431927, accepted by Codex1:7623585322. New formatted coordination7624015226/7624212143. Original632bfca7/PR112 and Platform PR118/122/123 preserved.
- S2 both VMs running, both K3s nodes Ready; retained ext4 App mount and backing stores healthy. Initial budget13.97/80USD; alerts enabled; no S3 operations.
- Both native schedules/notifications Disabled. Refresh-only state33→34→35, lineage/all managed IDs preserved. Public App TCP443 only; all previous NSG rules preserved. Ordinary Portal power operations need no session authority.
- Argo v3.6.6 four core components Running. Public TLS https://staging.astracode.app/argocd/200; anonymous app API401; authenticated deployer login/apps/settings200. Default admin/anonymous disabled, scoped Sync/read/log RBAC, exec disabled. Credential remains in private operator storage, absent from source/logs.

## Last session
- ADR0017 directly records owner timing/CD/public-HTTPS decisions; historical ADRs/evidence untouched. Reused only PR123 state-auth source/tests/ADR0016; Entra-only/SharedKeyFalse/anonymousFalse policy preserved.
- Terraform environment11mocktests, bootstrap8mocktests, reviewed-apply29tests PASS. Selected release policy22/delivery3/GitOps4tests PASS; actionlint changed5workflows PASS; strict selected OpenSpec/whitespace PASS.
- make test-quick and full make test PASS. Go1.25.8 target-toolchain full make test PASS; initial PR130/261a1fee hosted required CI PASS. Material native-bootstrap follow-up still needs its own CI/review.
- Minimal pinned Kustomize Argo install/ingress rendered and installed. Digest updater uses existing canonical receipt, native GitHub App token, latest-source check and non-force Git push; version-only commits skip publisher/image builds. Inactive until actual cutover/App setup.

## Broken or unverified
- WEBSITE https://staging.astracode.app/200; public problems200; unauthenticated profile401 (15:57UTC). Core Pods Ready including Judge2/2, both nodes Ready. Fresh Argo Sync Succeeded/Healthy after exact native Deployment adoption. No digest-update/rollback or production readiness claimed.
- Retained B operation55da224d recovery-required; actual schema1/1/1 versus B target1/2/1. Journal/data not reset; canonical-A1/1/1 restored; newer forward migration pending.
- Normal Terraform plan REJECTED: historical custom_data drift would replace both VMs. prevent_destroy retained; only refresh-only plans applied, zero cloud replacement.
- Argo staging bootstrap Application temporarily pins9b3c1f7c with canonical-A image/config identities, prune disabled. Legacy App managers stopped and boot-skipped via persistent gitops marker; journal retained. Native on-demand and legacy loopback admission fixtures PASS, including closed zero-replica bookkeeping and unchanged-only old ReplicaSet retirement. Corrected Argo3.6.6 native ClientSideApplyMigration=false after admission rejected intermediate client-side ownership migration; fresh Sync Succeeded after one-time exact Deployment replace (server dry-run accepted all6); workload admission retained.
- Owner-authorized canonical-publication per-run reviewer gate removed; branch policy/secret scope preserved. Owner reports App setup complete; readback shows Integration6170097 only in develop PR/CI bypass, absent from history/main. App probe48823629275 authenticated, but ran on an unmerged feature ref: reviewer R02 correctly rejects repository-secret scope. Source now restricts credential jobs to protected refs in existing canonical-publication Environment and validates publication/source/receipt before minting a token. Owner must copy original key into that Environment; repository copy removal and protected-ref authentication remain pending. Staging-only path guard retained. Codex1/7/9 paused; ownership preserved. Main registration is draft PR146/a7bba975 (two workflow files only, no production release); owner main protection applies. Source reviews and actual publication remain required. Publisher now checks canonical ancestry before secret-bearing work, validates with current protected develop CI and uses that exact verified source tooling; GitOps likewise reads its successful publication source.

- Native rendered snapshot409748bytes built with pinned Kustomize; GitOps5/native migration7 tests PASS; includes V3 Notification digest/profile/quiescence. Foundation e0cca3ab integration preserves4-owner/TLS/private-guard source. S2185/S3175 strict schema resources and native V3 admission PASS. Fixed staging PostgreSQL TLS arguments/mounts in its approved PodTemplate to match Deployment; no admission exception. Target Go1.25.8 make test and native V3 migration Docker build PASS. ARGOCD_ENABLED=true readback protects legacy workflow; publication remains disabled pending reviewed tooling/App. Snapshot separates feature-source merges from published live templates.

- S1 read-only VM inventory is empty; no production destination is verified. Do not point a production Application at S2 or provision S1/S3 to close a checklist. Production binding remains deferred to actual release readiness.

## Current review correction
- ChatGPT REQUEST CHANGES for be0402ad: PLATFORM-R01 first V3 absence; PLATFORM-R02 credential scope. R01 source permits only a verified Notification NotFound with schema0/catalog/file/target/fence checks, zero matching Pods and Ready nodes; other absence/permission/transport failures stay closed. One focused regression with8cases; native migration8/GitOps5 tests and actionlint PASS. R02 source uses native environment protection, pre-token publication/receipt checks and credential-free render; secure secret migration still pending. No merge/PASS claimed.

## Next action
- PR130 source checkpoint261a1fee published. Canonical-A restoration verified; continue normal digest/migration path and actual update/rollback. ChatGPT exact-commit PASS + required CI authorizes owner-bypass develop merge; no extra routine approval or fabricated GitHub review.
- Codex1 authorized only private Notification guard-revoke hunk on own branch. Codex2 owns schema3 release binding/TLS gateway provisioning; frontend stays off until acceptance.
- Keep original branches, persistent data, state security, sandbox/auth/outbox/attempt boundaries and all historical outcomes. No S3 activation or production release.
