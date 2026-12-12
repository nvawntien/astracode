# Argo CD on the retained S2 cluster

The minimal non-HA installation pins upstream Argo CD v3.6.6 at commit
`3d73af9026d331c8f939192cf76d7114dd39d8b7`. It removes ApplicationSet,
notifications and unused Dex components, pins placement to the existing App node
and caps controller resources. No application controller is replaced by custom
tooling. Installation uses the existing Kustomize approach:

```sh
k3s kubectl kustomize infra/kubernetes/argocd > /tmp/argocd.yaml
k3s kubectl apply --server-side -f /tmp/argocd.yaml
```

Run once through the existing authorized platform management path. This installs
the control plane and TLS ingress at `https://staging.astracode.app/argocd/`.
It does not make inactive application templates safe to synchronize. The default
admin and anonymous access are disabled. Create the `deployer` password verifier
in `argocd-secret` through the authorized private bootstrap path before exposing
ingress; plaintext credentials must remain in the operator's protected secret
channel. RBAC permits AstraCode Sync and read-only operations, with exec disabled.
The existing staging TLS certificate is copied within the cluster without logging
its private key; no certificate or credential belongs in source control.

Staging cutover is operational: the staging Application tracks develop with
automatic Sync and pruning disabled; obsolete guest CD is disabled. After
deallocation, native reconciliation recovered Synced/Healthy. Keep background
hook deletion and retain prior generated ConfigMaps for compatible rollback.
Never enable competing controllers. The production Application must reference a
verified separate destination and manual Sync; do not point it at staging's
namespaces. Production topology is not established by this installation.

[Current policy and actual verification](../../../docs/architecture/s2-operations.md).
