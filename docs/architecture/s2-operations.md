# S2 operations during the final sprint

[ADR-0017](adr/0017-s2-on-demand-and-application-gitops.md) records the current owner-directed policy. Historical windows, minimum off-time, session approvals, maximum duration, mandatory shutdown schedules and ordinary emergency timers are superseded for S2. S3 Azure Testing is deferred until features and production are complete; software tests continue.

## Start and stop

In Azure Portal, select the S2 subscription and resource group `astra-s2`. Authorized operators can **Start** `astra-s2-app` and `astra-s2-judge` whenever needed. Use **Stop** to deallocate them when no longer needed and check both power states. Retain the VMs, disks and databases. S2 may run 24/7 within available credits and budget. Check Cost Management and existing budget alerts; retain the existing emergency deallocation role. No session grant or timer is required.

Both native shutdown schedules must remain Disabled. Terraform retains their identities with `enabled = false` for S2. Never apply an old saved plan that re-enables schedules. Preserve resource identities, state lineage and locks; reject replacement or unrelated changes.

## Application delivery

S2 App alone accepts public TCP443. Team source-IP allowlists, mandatory browser client certificates and tester-session leases no longer gate public HTTPS. Other ports, internal services, Judge and other environments retain their restrictions.

Target: GitHub Actions validates/builds/publishes immutable images; Argo CD reconciles staging automatically from `develop`, production manually from `main`. Preserve release tags and exact staging-tested digests. Roll back compatible applications through Git revert and Sync, retaining applied schemas.

Cutover is **in progress**. Existing manifests are guarded, inactive templates, not yet an accepted GitOps deployment. Verify the retained App mount, K3s nodes, interrupted operation and owning schemas before activation. Disable legacy direct CD before Argo assumes workloads. A running VM or passing CI does not establish product availability.

Dashboard: **https://staging.astracode.app/argocd/**. Public HTTPS/UI200 and anonymous API401 are verified. Use the `deployer` account; its generated password is kept in the operator's private local credential file and must be delivered through the team's existing secure secret channel. Anonymous access and default `admin` are disabled. The deployer can read status/logs and Sync only the AstraCode project, with no interactive exec permission. Authentication/RBAC verification remains in progress.

Website: **https://staging.astracode.app/** currently returns503: **not product-ready**. Both nodes/backing stores are ready, but the retained operation is recovery-required and actual owning histories1/1/1 differ from release B's Problem2 target. Do not reset the journal or launch mismatched application images. See [progress](../../openspec/changes/simplify-application-cd/progress.md).

## State and access

Preserve [ADR-0016](adr/0016-authenticated-public-state-endpoint.md): state reachable without IP maintenance, Entra authentication, private containers, existing scoped RBAC, Shared Key and anonymous access disabled, HTTPS, native leases and unchanged lineage. Backup restrictions remain. Keep secrets outside Git/logs, private management, gateway JWT handling, judge isolation, storage checks and workload limits.

## Owner planning updates

Suggested owner-maintained plan changes: Platform/CI/CD to Codex2; Notification integration/shared tooling to Codex1; on-demand S2 acceptance; S3 activation/acceptance deferred until features and production finish. Preserve historical outcomes. Argo, website access, subsequent deployment, rollback and production GitOps readiness stay open until verified.
