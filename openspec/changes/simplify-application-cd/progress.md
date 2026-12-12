# progress.md — simplify-application-cd

## Verified live state
- S2 App/Judge running; K3s nodes Ready, retained ext4 App disk mounted, core Pods Ready/Judge2of2. Initial budget13.97/80USD, alerts retained. No S3 operations or production release.
- S2 schedules/notifications Disabled; public App443 only, management/backend/Judge restrictions preserved. Refresh-only state33→34→35 preserves lineage14a6c272-6513-9dc7-89b0-e8b6f8b756da/all managed IDs. Replacement-producing normal plan rejected; prevent_destroy retained. Entra-only state policy unchanged.
- https://staging.astracode.app/ and public problems200, unauthenticated profile401. Argo dashboard TLS200, anonymous API401, authenticated scoped deployer verified; admin/exec/anonymous disabled. Secrets remain private.
- Argo v3.6.6 control plane healthy; bootstrap9b3c1f7c/canonical-A schemas1/1/1, fresh Sync Succeeded/Healthy. Pruning off retains inactive extraneous resources/OutOfSync. Legacy guest managers stopped and boot-skipped. Historical interrupted B journal retained, no DB reset.
- Prepared postgres-public-ca/postgres-server-tls/migrate-control with retained identity; no DB migration/restart. Applied reviewed Argo project permissions for finite migration Job. TLS/control secrets never enter Git/logs.

## Source and review
- PR130 reviewed head818238f6: owner-supplied ChatGPT focused PASS on R01/R02,22applicable hosted checks green; merged via authorized develop bypass at589a2ca155664fa99bf625dff5de2b04a6aa0d80. No fabricated formal review or main bypass.
- R01 verifies first Notification absence using exact Kubernetes NotFound, retained target/authority/lock/no fence, schema0/catalog/files, zero Pods and Ready nodes; unexpected absence/permission/transport/node failures stay closed. Regression8cases/native8tests PASS.
- R02 protected-ref jobs use existing canonical-publication Environment, validate same-repository develop publication/SHA/receipt and render before token creation. Repository-only token, non-force push and staging-only path guard retained.
- Protected-develop probe48827024107 SUCCESS, then repository key deleted. Probe48827365246 SUCCESS with Environment secret only; repo secret list empty. Environment branch restrictions develop/main unchanged, no per-run reviewer gate. Feature-ref48825507829 credential job skipped. Initial feature-ref48823629275 remains historical exposure evidence.
- Canonical publication stays disabled. Disabled-publication push48827023523 cancelled to free the immediate protected-auth slot; no failed acceptance was hidden.
- Main registration PR146/797da5c5:16green checks, genuine formal reviewer bmngxn requested; approval absent. Normal main merge only after actual approval. Publisher rerun must rerun all jobs to resolve updated reusable main tooling.

## Current implementation
- Go1.25.8 make test, Terraform11/8/guard29, GitOps5, strict S2185/S3175 schemas and native admission passed. Original branches/Notification632bfca7 and Platform118/122/123 preserved.
- Post-review non-root/read-only image smoke found packaged coordinator import IndexError at /platform: parents[2] exceeded root depth. Follow-up uses safe parent traversal and adds image-build import validation. Native8tests, Docker build and actual non-root/read-only entrypoint import PASS. No database access occurred in this smoke.
- Follow-up branch fix/gitops-migration-image-import from merged develop589a2ca1; focused review/hosted CI pending for this narrow new correction.

## Remaining work
- Merge narrow import fix after focused PASS/CI, complete PR146's existing formal approval/normal merge, enable publication and rerun the develop push through current main tooling. Verify actual receipt/digest commit/Argo forward migration/website and compatible V3 rollback; none claimed complete yet.
- First Notification DB/control bootstrap must precede migration, after PostgreSQL TLS is operational. Do not run Notification plaintext or schema3 images against current1/1/1. Never roll back upgraded schemas to incompatible canonical-A images.
- S1 VM inventory empty; no verified production destination. Production manual/unreleased; S3 deferred. Codex1/7/9 ownership preserved while paused; Codex2 owns Platform, Codex1 Notification/contracts/migrations. Coordinate in issue94.
