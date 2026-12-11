# S2 operations during the final sprint

[ADR-0017](adr/0017-s2-on-demand-and-application-gitops.md) records the current owner-directed policy. Historical windows, minimum off-time, session approvals, maximum duration, mandatory shutdown schedules and ordinary emergency timers are superseded for S2. S3 Azure Testing is deferred until features and production are complete; software tests continue.

## Start and stop

In Azure Portal, select the S2 subscription and resource group `astra-s2`. Authorized operators can **Start** `astra-s2-app` and `astra-s2-judge` whenever needed. Use **Stop** to deallocate them when no longer needed and check both power states. Retain the VMs, disks and databases. S2 may run 24/7 within available credits and budget. Check Cost Management and existing budget alerts; retain the existing emergency deallocation role. No session grant or timer is required.

Both native shutdown schedules must remain Disabled. Terraform retains their identities with `enabled = false` for S2. Never apply an old saved plan that re-enables schedules. Preserve resource identities, state lineage and locks; reject replacement or unrelated changes.

## Application delivery

S2 App alone accepts public TCP443. Team source-IP allowlists, mandatory browser client certificates and tester-session leases no longer gate public HTTPS. Other ports, internal services, Judge and other environments retain their restrictions.

Target: GitHub Actions validates/builds/publishes immutable images; Argo CD reconciles staging automatically from `develop`, production manually from `main`. Preserve release tags and exact staging-tested digests. Roll back compatible applications through Git revert and Sync, retaining applied schemas.

Cutover is **in progress**. Argo has restored the verified canonical-A application (schemas1/1/1) using temporary bootstrap overrides pinned to source9b3c1f7c. All core Pods and both nodes are Ready; a subsequent Sync succeeded. Legacy App activation/poller services are stopped and boot-skipped using the persistent GitOps marker; the interrupted legacy journal is preserved. Automatic publication and version-update delivery are still unverified. `ARGOCD_ENABLED=true` gates the legacy CI delivery path; `M013_PUBLICATION_ENABLED=false` remains until reviewed publisher registration (PR146), develop integration (PR130) and the GitHub App are ready. Keep its private key only in the existing branch-restricted canonical-publication Environment, never as a repository secret. Credential-bearing updater runs on protected main after validating the same-repository develop publication, exact source and canonical receipt; only the staging GitOps directory may be committed. An inventory read found no S1 VMs; production must use its separately verified destination, never S2. Pruning remains disabled, so retained inactive resources may appear OutOfSync.

Dashboard: **https://staging.astracode.app/argocd/**. Public HTTPS/UI200 and anonymous API401 are verified. Use the `deployer` account; its generated password is kept in the operator's private local credential file and must be delivered through the team's existing secure secret channel. Anonymous access and default `admin` are disabled. The deployer can read status/logs and Sync only the AstraCode project, with no interactive exec permission. Authenticated login, settings/application readback and anonymous denial were verified. The password file is `/home/vantien/.cache/astracode/codex2-final-sprint/session/argocd-deployer.password`; access it only through the authorized operator account and existing secure secret channel.

Website: **https://staging.astracode.app/** returns200 with normal public TLS validation (2026-12-11 15:57UTC). Public `/api/v1/problems?limit=1` returns200; unauthenticated `/api/v1/me` returns401. All core application Pods are Ready, including the Judge worker/executor. This verifies the restored baseline, not unfinished feature readiness. The retained legacy B operation remains recovery-required and was not reset; canonical A matches actual schemas1/1/1. See [progress](../../openspec/changes/simplify-application-cd/progress.md).

## State and access

Preserve [ADR-0016](adr/0016-authenticated-public-state-endpoint.md): state reachable without IP maintenance, Entra authentication, private containers, existing scoped RBAC, Shared Key and anonymous access disabled, HTTPS, native leases and unchanged lineage. Backup restrictions remain. Keep secrets outside Git/logs, private management, gateway JWT handling, judge isolation, storage checks and workload limits.

## Owner planning updates

Suggested owner-maintained plan changes: Platform/CI/CD to Codex2; Notification integration/shared tooling to Codex1; on-demand S2 acceptance; S3 activation/acceptance deferred until features and production finish. Preserve historical outcomes. Argo, website access, subsequent deployment, rollback and production GitOps readiness stay open until verified.
