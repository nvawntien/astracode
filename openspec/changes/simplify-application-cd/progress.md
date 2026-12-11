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
- make test-quick and full make test PASS. Final current source verification repeated; Go1.25.8 available and target-toolchain full run in progress.
- Minimal pinned Kustomize Argo install/ingress rendered and installed. Digest updater uses existing canonical receipt, native GitHub App token, latest-source check and non-force Git push; version-only commits skip publisher/image builds. Inactive until actual cutover/App setup.

## Broken or unverified
- WEBSITE https://staging.astracode.app/ returns503, not product-ready. No staging update/rollback or production readiness claimed.
- Retained B operation55da224d recovery-required; actual schema1/1/1 versus B target1/2/1. Journal/data not reset; safe migration/application cutover pending.
- Normal Terraform plan REJECTED: historical custom_data drift would replace both VMs. prevent_destroy retained; only refresh-only plans applied, zero cloud replacement.
- Argo has not assumed application workloads. Legacy CI path remains available until validated cutover; ARGOCD_ENABLED guard prevents concurrent CI guest CD once enabled.
- Owner will configure GitHub App ruleset exception/credentials; no bypass inferred. Main workflow registration/source reviews and actual publication remain required.

## Next action
- Publish source checkpoint for existing protected review; continue minimal native application/migration cutover independently of future features.
- Codex1 authorized only private Notification guard-revoke hunk on own branch. Codex2 owns schema3 release binding/TLS gateway provisioning; frontend stays off until acceptance.
- Keep original branches, persistent data, state security, sandbox/auth/outbox/attempt boundaries and all historical outcomes. No S3 activation or production release.
