# R10 — Disabled Foundation delivery implementation

Historical M0-13 v1 releases package **six applications and three owning databases**.
The authorized source extension adds explicit v2 with seven images/four owners; historical v1 validation stays exact. It cannot provide
Notification health/schema/no-effects acceptance. No live deployment or managed resource is changed. Source wiring is authorized; execution is separately gated.
The Notification-owned [Dockerfile](../../../../services/notification/Dockerfile) and exec probe are prepared;
[staging-only workload](../../../../infra/kubernetes/overlays/staging/notification.yaml) is registered only in
the existing protected staging render. It remains inactive and must never be applied through a separate path. Normal Foundation staging remains mandatory.

## Exact approval scope

The bounded Platform/release-owner contract extension is authorized within F08/F09, coordinated with M0-13 and M0-14.
It changes no business behavior, topology, delivery plan, feature-child ownership or managed activation policy.
The Orchestrator independently accepted the bounded scope at b058120 and now authorizes source implementation:

| Owning surface | Required reviewed change and acceptance |
|---|---|
| `scripts/release/policy.py`, `build.py`, release tests and CI image matrix | Add `notification-service` to exact image/application inventories; exact Git-archive source build, Go1.25.8/amd64, pinned base, OCI revision/source/created identity, reproducibility check and registry digest verification. Add owning Notification schema2 and catalog fingerprint; reject missing/extra/incorrect image or migration evidence. Do not reinterpret a six-image receipt as seven-image evidence. |
| Protected `release-candidate.yml` reusable CI/OpenSpec references | Advance to a reviewed main commit that actually checks/builds Notification; preserve required checks, human review, OIDC, immutable provenance, publisher identity and release-admission rules. No bypass or mutable workflow reference. |
| `infra/postgres/managed` bootstrap/owner/runtime-login, prefix packager/coordinator/catalog | Add `notification_db`, non-login `notification_owner`/`notification_runtime` groups and scoped migration/runtime login provisioning through existing secret workflow. Package Goose00001+00002 with exact source/catalog hashes. Runtime has only reviewed DML/read-version grants, no CREATE/DDL/Goose mutation, owner membership, cross-service grants or public access. Preserve existing three owners and writer fencing. |
| Notification startup-role verifier | Reviewed extension to recognize the managed `notification_service` login's exact `notification_runtime` membership, while preserving all current privilege/version checks and isolated local fixture identity. Current `notification_app` equality is intentionally insufficient for the managed role model; do not silently relax it. Test unexpected membership/owner/DDL grants fail closed. |
| `infra/kubernetes` staging overlay, jobs, node permits/launch guard, connections/network policy, release configuration inventories | Register staging-only disabled workload on existing app node; one replica only during separately authorized staging, no base/production activation. Integrate existing suspended migration Job and writer lease before startup. Supply guard/permit mounts and admitted source/digest/identity, no bypass entrypoint. Nonroot/read-only root, 50m/64Mi requests, 1CPU/512Mi caps, no service token. No public Service, Ingress, gateway route or business listeners. DB-only restricted egress plus existing platform necessities. |
| Platform secrets/identity | Secret references only, approved runtime-role credential injection and verified PostgreSQL TLS/CA/hostname. No credentials or fixture passwords in image, YAML, argv, logs or evidence. Distinct migration/runtime identity. No new SMTP/Kafka/Auth/Contest/Problem credentials or permissions needed for this disabled stage. |
| Protected staging/lifecycle, rollout/smoke/rollback tests | Extend existing immutable release/render/bundle inventories and guards. Run the Notification assertions below with an explicitly authorized environment/window; record actual result, source, release digest, migration prefix/catalog, pod imageID and scope. Retain all existing service smoke assertions. |

This is the explicitly authorized bounded source extension through the existing protected release pipeline. No standalone kubectl/Compose
Notification staging route or additional unmanaged publisher is proposed. M0-13 tests must reject stale exact
inventories and validate Notification-aware release/rollback behavior. Other agents' worktrees are untouched.

## Offline package verification now

`python3 scripts/notification/check-packaging.py` validates Dockerfile/candidate safety and performs two clean
CGO-disabled executable builds with byte equality, including the schema+health exec probe. It does not start a
container, access a database, publish an image or validate managed readiness. The Go base index is pinned to
`sha256:8e02eb337d9e0ea459e041f1ee5eece41cbb61f1d83e7d883a3e2fb4862063fa`; registry metadata was read with
`docker buildx imagetools inspect golang:1.25.8-alpine --format '{{json .Manifest}}'`. No image was run in the original correction window.

Prepared image check, to run in approved hosted build verification after release-owner review:

```sh
# Use a clean git archive of the reviewed exact source, never a dirty local context; do not push.
docker buildx build --platform linux/amd64 --push=false \
  --build-arg VERSION=sha-<source-sha> --build-arg COMMIT_SHA=<source-sha> \
  --build-arg BUILD_TIME=<source-commit-UTC-time> --build-arg SOURCE_DATE_EPOCH=<commit-epoch> \
  --file services/notification/Dockerfile --output type=oci,dest=<temporary-oci-path> <sealed-source-directory>
```

Verify the OCI config entrypoint/nonroot user/labels, amd64 executable and trust-store presence, source tree
hash, migration bundle identity and reproducible config/layer identity for fixed source/time/toolchain. Hosted
publisher adds its existing provenance and verifies pushed immutable digest; a local binary match is not that
proof. Actual current source build evidence is recorded in the Foundation progress/verification checkpoint. No migration or image registration is inferred.

## Authorized future staged smoke

1. Verify admitted immutable release contains the Notification image and owning migration catalog at schema2;
   verify actual running pod imageID, protected source identity, rollout writer lease and guard permits.
2. Existing migration-before-start Job succeeds with Notification-only reviewed migration credentials. Runtime
   schema2 check succeeds; reject wrong version, owner/extra-grant identity and unverified TLS. Exec health probe
   checks local `/healthz` plus current read-only schema/role readiness within4s; no public route exists.
3. Assert all business capabilities disabled and no consumer/scheduler/SSE/SMTP/reminder goroutines, exposed
   API listeners or outbound business connections. Record sanitized baseline/after counts and recipient-version
   sums for all11 owning tables over a bounded observation interval. No synthetic business effect is injected.
   No table effects or email attempts; existing Auth/Submission smoke remains successful. Health alone is insufficient.
4. Exercise SIGTERM under admitted shutdown window: application budget5s, pod grace10s, no force-kill, no effects;
   verify failed readiness after schema/role invalidation using controlled isolated staging evidence only.
5. Preserve exact release/source/schema, health/no-effects/shutdown and existing-service regression receipts;
   independent staging acceptance is required before archive and F-READY. Fixtures are not staging receipts.

## Rollback and cleanup

Use existing protected rollout/writer-fence/rollback workflow only. Quiesce and scale Notification to zero,
revoke launch permits, verify no running attempt/effect worker, restore admitted previous workload/config and
leave owning data/migrations intact. Old schema1 binary must refuse schema2; do not force it to start or auto-run
Goose Down. A reviewed forward fix or compatible image is required. No database destruction, role deletion,
credential rotation or shared-service scale change is implied. Clean only authorized temporary smoke artifacts;
retain sanitized lifecycle evidence. No Azure resource startup, provisioning, deployment or activation authorized.

## Focused dependency review packet

Historical decision: **Review this dependency first**. The subsequent independent scope PASS and Orchestrator
resume instruction authorize implementation within F08/F09. R09/R11 remain accepted; no local SQL window is renewed.
Architecture/source review does not constitute actual staging, certificate, managed-role or readiness acceptance.

Concrete files with hard-coded inventories/bindings that need coordinated modification under that approval:

- Image/release: `.github/workflows/ci.yml`, `.github/workflows/release-candidate.yml`,
  `scripts/release/build.py`, `scripts/release/policy.py`, `scripts/release/test_package.py`,
  `scripts/release/test_policy.py`, `infra/azure/lifecycle/release_catalog.py`.
- Managed owning DB/migrations: `infra/postgres/managed/bootstrap.sql`, `owner.sql`, `runtime-login.sql`,
  `package-prefixes.sh`, `coordinator.py` (all in that directory), plus owning-role/catalog tests in
  `infra/postgres/managed/tests/check-fence.py`. Keep official Goose versioned sources in
  `services/notification/migrations/`; no runtime DDL. Extend the existing prefix/catalog, not a second Job.
- Runtime secrets and guarded workload: `infra/azure/lifecycle/runtime_secrets.py`, `permits.py`, `node_agent.py`;
  `infra/kubernetes/base/node-permits.yaml`, `admission.yaml`, `connections.yaml`; staging overlay
  `infra/kubernetes/overlays/staging/kustomization.yaml` and a new staging-owned Notification workload/ServiceAccount
  manifest there. No Notification object in testing/production overlays, no public Service/Ingress.
- Owning verifier: `services/notification/internal/adapter/outbound/persistence/postgres/schema.go` and its tests,
  adapting exact managed role membership without weakening current local or managed privilege checks.
- Rollout/smoke evidence: `infra/azure/lifecycle/app_rollout.py`, `smoke.py`, `test_rollout.py`, `test_smoke.py`,
  `test_migration_job.py`; `scripts/release/test_delivery.py`, `test_verify_receipts.py` and
  `infra/kubernetes` admission/render/guard tests as identified by the platform owner.

Dependency review must additionally inspect existing `infra/postgres/managed/Dockerfile`, `catalog.sql`,
`bootstrap-host.py`, `drain-login.sql`, `fencer-login.sql`; `infra/azure/lifecycle/configuration.py`,
`migration_job.py`, `authority.py`, `kube_rollout.py`; `infra/kubernetes/base/jobs.yaml`, `kustomization.yaml`,
network-defaults and node-guard bindings; `.github/workflows/staging-deploy.yml`. Some consume inventories
dynamically and may need only regression evidence. Do not edit them merely because they appear here. Final
review must distinguish exact modifications from unchanged transitive contracts before implementing.

M0-13 compatibility: retain the same immutable source/OCI catalog, protected main reusable executors, release
admission, app node, launch-guard/permits, writer lease and protected staging workflow. Existing application
images, public routes and executor topology remain unchanged. M0-14 compatibility: add a fourth **owning**
prefix/catalog/identity through the same serialized migration coordinator, schema fingerprints and restricted
runtime-role protocol. Preserve writer fencing, drain and catalog rollback checks for existing owners; an
additive owner must not silently invalidate an old release receipt or authorize a schema1 image against schema2.
The platform review must decide backward compatibility/receipt-version transition explicitly.

Committed-ref conflict assessment (read-only, no other worktree entered): develop
`0855e6bb8cf66af1484294952048c0170c427dc7`; open M1-13 PR89 head
`3ce3892b413344bd6d76ca0122c281afe1d70165` owns relay/publication scheduling and may alter owning migration
assumptions; its runtime implementation is not taken over. M1-03 PR92 head
`06e83ee637bf62e40c770d76bb17528cd64280ab` owns guarded staging content activation. Observability PR84 head
`0117fddb05f1fde2bb357d7fc60fc9146899cf45` may overlap shared lifecycle/config/logging surfaces. Coordinate shared
platform files and resource windows before writing/running anything; absence of a textual conflict does not
prove migration/release compatibility. Current committed file-list comparison finds no shared platform file in PR89, an actual
`infra/postgres/managed/tests/check-fence.py` overlap with PR92, and `.github/workflows/ci.yml` overlap with PR84.
Re-fetch and compare exact committed file lists at approval/implementation.

Scope review has passed. Source acceptance requires review of the bounded file/inventory and receipt-compatibility changes, one accountable
platform integrator, validate offline exact-source image build/catalog/role/render/guard/smoke/rollback tests,
then independently review those changes and exact-head CI. Only a later explicitly authorized staging window
can produce the health/schema/no-effects/shutdown and existing-service evidence above. Source evidence is recorded separately from those future runtime results.
Foundation staging/archive and F-READY remain pending. DEV-READY has separate limited local approval.

## Version transition and execution gates

v1 has no contract_version field and keeps its original OCI media type, six images/three owners, nine CI
aggregates and both original environment inventories. v2 explicitly declares contract_version2 in CI and
release, uses application/vnd.astracode.release.v2+json, requires the Notification contract aggregate, image,
schema2 files/catalogs and a staging-only runtime inventory. Mixed profiles, extra/missing images/owners,
unknown versions and Notification in S3 workload inventory fail closed. Old immutable receipts are unchanged.

The existing protected-main reusable CI/OpenSpec pins remain unchanged: this instruction does NOT activate
a new executor. An old pinned CI cannot emit v2 evidence and the new publisher refuses Notification source
with v1 CI. Promotion of the reviewed platform package/main executor and its immutable workflow pins is a
separate Orchestrator action; no mutable ref or alternative publisher is introduced.

Managed preparation uses bootstrap-host --contract-version2, the existing serialized coordinator/one-use Job,
exact runtime grants and verified TLS. Staging references postgres-server-tls and postgres-public-ca; certificate
issuance/secret delivery and libpq service bindings are not provisioned here. Notification login must inherit
only notification_runtime, own no tables and have no owner/DDL/Goose mutation privilege. No external SQL/FK.
Migration image builds generate catalog prefixes using PostgreSQL; that additional resource-sensitive build
requires its own authorized window and is NOT implied by the Notification application OCI build.

First v2 staging requires an explicitly reviewed schema-compatible v2 fallback. A historical three-owner v1
release is not a valid rollback after four-owner migration. Existing fallback/schema/writer-fence protection
remains in force; no automatic Goose Down or database destruction.

The staged smoke uses only the fixed read-only exec command, protected by CONNECT admission, exact Pod/
source identity and restricted poller authority. It compares counts/fingerprints for all11 owning tables, then
exercises Kubernetes SIGTERM while retaining the existing launch guard's stricter one-second child grace.
Revoking before SIGTERM would prove only forced fencing and is therefore not used as clean shutdown evidence.
Positive CRI exit0, bounded shutdown, restart and unchanged state are required; any failure closes admission.
The ordinary existing Auth/Problem/Submission/Judge smoke still runs first. Offline fixtures prove none of this
against a real API server, certificate, managed database or physical process; actual staged receipts remain mandatory.

## Actual application-package and managed-role evidence

At source `44923851af385232a2c67440828286413dcae732`, the application image passed two exact-source
OCI exports with identical manifest/config/layers, nonroot amd64 executables and trust store. See the
[application image receipt](../evidence/add-notifications-core/notification-image.json). No image ran or was
published. The later source8467baca migration-image/catalog-prefix build passed in95s under its separate authorized
window; see [actual image receipt](../evidence/add-notifications-core/migration-image-verification.json). Historical application-image evidence is unchanged.

The separately authorized corrected managed-role run passed the valid grant case and eleven negative cases
in11.395983s including independently verified cleanup; observed one1CPU/512MiB/tmpfs-only container. See
[the receipt](../evidence/add-notifications-core/managed-sql-run-2.json). It used local SET ROLE and does not
prove managed login/TLS, secret provisioning or migration-coordinator operation. The subsequent ADMIN OPTION guard is covered separately by source8467baca
[managed run3](../evidence/add-notifications-core/managed-sql-run-3.json):13/13 cases PASS in25.676989s
including independently verified cleanup. Earlier source receipts are not reused for changed source. Frozen member schema2/interfaces/REST r1 remain unchanged.

The Orchestrator released M0-14 for the completed bounded Notification window. All successful Foundation
resource authorizations are consumed; cleanup and lock release were independently verified. Do not rerun
them. Formal protected review/merge, executor/package promotion and actual staging/managed acceptance remain
separate; DEV-READY continues under its existing limited approval.

## Prepared bounded staging session — not execution authorization

The accepted technical Foundation checkpoint is f437e1b6; receipt-only metadata updates require exact-head CI.
The protected develop ruleset still requires an eligible independent approval including last-push approval,
resolved review threads and required technical checks. Cross-tool review provenance must be recorded honestly.
No merge authorization or formal GitHub approval is implied by the accepted technical closeout.

After protected merge/postmerge CI, request release-owner approval for the reviewed immutable v2 main
executor/package transition and a schema-compatible v2 fallback. Require actual image digest/source,
migration catalog2, runtime/migration identities, TLS and secret availability before staging admission.
Use only the existing main-bound staging-deploy workflow and environment protection. Proposed bounded
execution is15 minutes with at most one Notification replica,50m/64Mi requests,1CPU/512Mi limits,60s
read-only no-effects observation and admitted shutdown proof. Approval must identify the immutable release,
fallback, environment/window, resource owner and cleanup scope; no Azure startup is implied.

Run existing-service smoke first, then the five Notification assertions above. Stop on failed admission,
wrong image/schema/role/TLS, changed owning business state, forced shutdown or failed existing-service smoke.
Rollback through the existing protected writer-fenced path to compatible v2 state; scale Notification to zero,
revoke permits after shutdown proof, preserve data and never automatically Goose Down. Record actual staged
receipts before separately authorized official archive and postmerge/F-READY publication. This plan does not
authorize deployment, provisioning, publication, merge, archive or managed activation.
