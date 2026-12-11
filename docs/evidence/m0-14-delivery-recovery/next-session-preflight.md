# M0-14 next S2 session preflight — authorization pending

**Task 6.2 remains open at 7/8.** The subsequent master directive authorizes one
attended bounded session and a state-only source correction. This preparation
record is not evidence that its execution prerequisites have passed. Historical
requests in `s2-authorization-request.md` carry stale bindings.

## Frozen releases and recovery rule

Reuse the published artifacts without rebuild or republication:

| Role | Source | Canonical bundle | Schema | Permitted use |
| --- | --- | --- | --- | --- |
| A | `a72fb5ba40162e6bdba34276846125b90d73c131` | `sha256:7c6b2602128242e68ab15f5e86e3017d5b1cf199090dcc5a5654e876cc612179` | 1/1/1 | Historical verified release only; while the retained failed release is B, production recovery must name B, even if fresh histories remain1/1/1. |
| B | `0855e6bb8cf66af1484294952048c0170c427dc7` | `sha256:b79f0f041eb1a6d86015d546371cdd552c5c381e4a2ea63bfd9b040fecd3ad78` | 1/2/1 | Published V1 bridge. Verify actual runtime history before using as C fallback. Receipt body SHA256 `828a29223ad0b12dd8d6e671588f49796ca9958cc0602b4d2dec8eefaf997955`. |
| C | `55d867396df0a3d3a1d5d6f961d7ed1f860d9214` | `sha256:21ed38e2b8d33414d1edabed2b19f3bc169e4f69ead6fdcae486d436da1bdb6e` | 1/2/1 | Unchanged canonical M0-14 V2 target; deploy only after B is actually verified. |

The B receipt passed the frozen V1 reader and its OCI digests were read back.
B/C owning migration SQL bytes are identical; A differs only by lacking Problem
migration 2. This confirms B as the compatible bridge, not as a runtime-verified
release. Do not allow a down migration. If recovery produces `forward-required`,
require the complete durable B-bound proof and matching epochs, then dispatch
the separate protected B forward operation on those same epochs. Never infer or
write that proof manually.

## B failure boundary and remaining uncertainty

For protected workflow `48346408797`, the App Run Command was accepted after
B dispatch. The protected workflow ended at `16:25:06.424Z` with
`missing protected guest delivery result`; the retained operation deadline was
`16:24:56.951Z`. Saved post-failure state records Judge group-empty, Submission
scaled to zero, and refusal of the Submission `stopped` confirmation. The
activation path requires fresh same-epoch node observation and exact termination
evidence. The archived RPC record hides the underlying refusal reason. A stale
observation, epoch mismatch, or another stop-confirmation condition remains
possible; none is proven.

The retained B operation to re-read is
`55da224d-4e09-405c-953d-ffecd3a407b3`. The last saved App journal read showed
`recovery-required`, B in flight, A last verified, `forward_required=null`, and
no migration Job/UID or observed migration versions. Saved owning histories were
1/1/1 with no fences; the named migration Job was an old completed A-era Job.
The Dec 10 Kubernetes Job reads failed because scoped certificates were stale.
Thus the last observed evidence does not establish a migration failure or a
fresh current Job absence. **Do not diagnose a database migration defect.**

Saved Judge permit-worker observations were inactive at 15:35Z, active at
15:55Z and 16:28Z, with both node observations fresh at 16:07Z. No observation
payload was retained at the actual failed stop confirmation. Permit-worker
inactivity is not a proven cause. During a future authorized attempt, record,
with one timestamp and operation/epoch binding, both role unit states, exact
node-observation payloads and ages, boot IDs, Pod UIDs, exited CRI identities,
the protected rollout phase, Journal state, owner histories/fences, migration
Job/Pod UID and terminal state, and outstanding Run Command state. Capture the
inner protected RPC error before cleanup. Do not change the Journal or admission.

## Dec 10 preparation failure and corrective artifact

The one-off Judge certificate-install payload failed at
`tempfile.NamedTemporaryFile` because it omitted `import tempfile`; its outer
ARM operation reported provisioning success while guest output contained the
traceback. The earlier App payload copied an incorrect Judge public-key digest;
the verified digest was
`2f2c265f0acf5ce23801defbf0cf9f1e91c5c7f1cdf2509441e7f852d643305d`.
App renewal succeeded for four identities but stopped `astra-node-permits`,
`astra-poller`, and `astra-activation` without restoring their prior active
states. Judge renewal stopped `astra-node-permits` and failed before replacing
the kubeconfig. The resulting renewed certificates expired at about 10:00:33Z
on Dec 10 and are unusable for a future window. Five session CSRs and private
kubeconfig backups remain to be inspected; their presence and identity must be
checked on the guest before any cleanup. Never copy or print key material.

`guest_maintenance.py` is the corrected, offline-prepared replacement for those
one-off certificate edits. It imports `tempfile`, verifies current-context user,
full expected certificate subject, client-auth EKU, current trust root, public
key match to the private key already in that kubeconfig, a positive minimum
lifetime, and an expiry no later than the approved cutoff. It prepares a
candidate with `kubectl config set-credentials`, verifies that only the target
embedded certificate changed, preserves a unique original backup and exact
owner/mode, atomically replaces the kubeconfig, and emits one
`M014_CERT_RESULT` marker bound to an operation ID. Optional exact unit handling
stops only approved M0-14 units and restores each prior active state on success
or failure. It never edits RBAC or deletes retained backups/CSRs. A bounded
`gate` subcommand requires the remaining phase budget plus cleanup reserve.

For Azure delivery, the `package` subcommand makes a mode0600 shell payload that
embeds the exact reviewed Python source in a quoted heredoc and runs it with
`python3 -`. It adds the unique operation ID and rejects payloads without
`--apply` and either exact service quiescence or an externally verified
quiescence assertion. The generated payload passes `bash -n` and local shell
execution before it is supplied with the local CLI's supported
`--scripts @<file>` input. This was tested as a local fixture only; no Azure
command was sent. Parse the actual Run Command JSON with exactly one successful
marker and the expected operation ID; provisioning state alone is insufficient.
Keep verbose diagnostics in private guest files and retrieve/hash them separately
because Run Command returns only a bounded output tail. Do not issue overlapping
Run Commands to one VM.

The future invocation shape is:

```bash
python3 -B docs/evidence/m0-14-delivery-recovery/guest_maintenance.py package \
  --output "$M014_PAYLOAD" --operation-id "$M014_OPERATION_ID" -- \
  --kubeconfig /etc/astracode/activation.kubeconfig \
  --certificate "$M014_ISSUED_CERT" --username astra-activation \
  --subject "$M014_EXPECTED_FULL_SUBJECT" \
  --expiry-cutoff "$M014_APPROVED_CUTOFF_UTC" \
  --minimum-remaining-seconds "$M014_REQUIRED_REMAINING_SECONDS" \
  --backup "$M014_UNIQUE_BACKUP_PATH" --service astra-activation --apply
bash -n "$M014_PAYLOAD"
az vm run-command invoke --ids "$M014_VM_RESOURCE_ID" --command-id RunShellScript \
  --scripts "@$M014_PAYLOAD" --output json > "$M014_RUN_COMMAND_RESULT"
```

Use the exact service set for the selected kubeconfig, unique operation/backup
names, current guest certificate path and new cutoff. Read the complete private
response and pass its bytes to `parse_guest_result` with that same operation ID;
do not infer install success from the ARM command's provisioning code.

`parse_guest_result` accepts actual ARM result bytes, text, or JSON-shaped
`value[].message` and requires exactly one successful marker for the expected
operation ID. ARM `ProvisioningState/succeeded` alone is not guest success.
Do not accept a `validated` dry-run result as an installation.

Focused offline command:

```bash
python3 -B docs/evidence/m0-14-delivery-recovery/test_guest_maintenance.py
```

The fixture generates temporary synthetic certificates with local OpenSSL and
uses fake kubectl/systemctl executables. Its 12 focused tests exercise actual
helper execution and Azure shell payload packaging/interpretation, atomic
install/backup/mode preservation, idempotency, wrong subject/key, expiry, failed
candidate preservation, service restoration after both outcomes, bytes/text/
Azure-result parsing, operation-ID binding and exact deadline reserve.
It does **not** prove actual guest tool availability, S2 API permissions,
certificate issuance, service health, or live compatibility. No tracked
production reader, release, admission, Journal, or schema artifact changed.

## Pre-start checks and retained-state reconciliation

At `2026-12-10T13:08:16.213984Z`, the available Azure CLI context was enabled in
AzureCloud, but `az vm list --show-details` returned no Astra VM records. This
does not establish that the target VMs are absent, deallocated, or inactive; the
query omitted explicit subscription/profile selection. That early empty result
was superseded by the restored profiles and explicit target query below. See
[`m014-next-session-azure-context-read.json`](m014-next-session-azure-context-read.json).
Do not infer safe off-time or start eligibility from the earlier empty result.

At `2026-12-10T13:54:54Z`, explicit subscription reads verified both exact VM
IDs deallocated and refreshed Activity Logs, native schedule records, and
operator-source probes. The live findings and authority map are in
[`s2-live-preflight-20261210.md`](s2-live-preflight-20261210.md). The
consolidated authorization is still blocked: the current operator egress checks
disagree, the previously reviewed NSG destination has changed, and the S4
Terraform state backend used by S2 denies this host at its network firewall. Do not
use the stale Dec 9 plan, select a source by guess, or broaden the state
firewall. Capture fresh evidence again immediately before any authorized
startup, and retain complete command outputs and exit statuses:

The `2026-12-10T14:09:39Z` refresh reconfirmed both VM IDs deallocated and
provisioned, no later VM Compute activity, unchanged `1100Z` shutdown schedules,
and no App TCP 443 ingress rule. The App had been off 11,320.900516 seconds and
Judge 11,322.390997 seconds. Without a new off-time exception, the earliest
12-hour point is `2026-12-10T23:00:58.099Z`, conditional on a fresh Activity Log
and power read. Two egress endpoints report bare IPv4 hash `daf4a5fd…` and two
report `7d1f51af…`. Neither is verified as the authenticated browser's source.
The current App private-address hash is `d42b7601…`. The exact latest
read and the prepared, unsubmitted single-session request are recorded in
[`s2-live-preflight-20261210.md`](s2-live-preflight-20261210.md) and
[`s2-authorization-draft-20261210.md`](s2-authorization-draft-20261210.md).

| Preflight item | Offline result | Must be checked live before mutation |
| --- | --- | --- |
| A/B/C canonical receipts, source/bundle/schema identities, V1 compatibility, B/C migration SQL/catalogs and protected rollback path | **Verified** in the committed release/bridge evidence; identities above are frozen. | Existing App receipt reader and private registry credentials must retrieve exact B/C receipt/image; current owner catalogs, system IDs, fingerprints and recovery point must still match. |
| Host reader archive | **Verified** source `1a8bebcc5e8214e9a048244e06bdd44ccfe9d307`, archive `docs/evidence/m0-14-delivery-recovery/host-readers.tar`, SHA256 `79cd19a0d54d553c611828967086ac0fec611f8bdfeab2e4e1fd89fba90f585f`, 389120 bytes; package provenance is committed. | Verify both installed capability records, exact package/source, no pending marker, executable bytes and service-user path traversal. Reuse accepted storage and install package. The earlier package did not pass a service-user traversal probe until known root-owned public directories were corrected; verify this live. |
| Guest maintenance helper | Corrected local source SHA256 `f58a35b162c6708582403369c600b79ffa8664b5ceac2eca0b6a665a19ffad0a`; test source SHA256 `c33afb7abbf0f60dbcdc699af8f4d3b4bacca19dcc9b25ec9da840d2b78155c1`; 12 offline tests pass. | Verify guest Python, kubectl/OpenSSL/systemd availability and supported versions before executing. No guest invocation has used this helper. |
| Browser and resource acceptance scripts | Previously frozen source SHA256: `staging-browser.mjs` `47a8f1e006249bcc080be16224ea7aa940e138ba55eafe95c5c985bbccb802e0`; `staging-resource-snapshot.py` `373f953c1bcffa2e3802f1e3cc2c651129e67b664171eda738f28ad90a8d903e`. | Parse fresh exact inputs, confirm existing Playwright/browser inputs, current SAN/source binding, release-bound operator grant, expiry time and reader telemetry endpoints. Run the real browser and sampler only in the approved window. |
| Protected delivery | The existing main `staging-deploy.yml`, first-attempt flow, request parser and native `s2-delivery` environment are in prior committed workflow evidence. | Build fresh request IDs/source/fallback/operation/history inputs from actual state; run the production request parser; verify required Environment approval and exact delivery flag before dispatch. Old `actual-delivery-requests.json` is dated and is not reusable. |
| Credentials and named RBAC | Source manifests have the exact namespaced `get` of `configmaps/node-observation`; no broad permission is part of the package. | Dec 10 scoped clients are expired. Verify retained backup/CSR ownership and active config first; renew all five with original keys, actual deadline and exact scopes. Test positive and negative permissions. Confirm poller GET works in both namespaces. |
| Network and operator route | NSG readback confirms no inbound App TCP 443 rule. Latest probes split two-to-two between bare IPv4 hashes `daf4a5fd…` and `7d1f51af…`; neither is verified as the authenticated browser's source. The current App private-address hash is `d42b7601…`; old source and destination bindings are stale. The previously reviewed App-only HTTPS/mTLS/SAN/private-backend design remains the intended shape. | Establish the actual browser source, bind exactly one current `/32` and the current App private `/32` into a fresh rule plan, then remove only that rule and verify restoration. Do not widen monitoring or management access. |
| Shutdown and spend controls | Both VMs and their last deallocations are verified in the live read. Native schedules are still enabled at 11:00 UTC with notifications disabled; prior 10:22 cutoff was exceeded by about 38 minutes. | Generate and review a schedule-only plan from current state; bind both the native UTC schedule and protected App host window to the new cutoff. Verify emergency role and allow the full 20-minute cleanup reserve. |

1. Refresh current UTC time, source, VM/disk identities, power state, Activity
   Logs, continuous off-time, budget, flags, and Run Command state. The live
   `14:09:39Z` snapshot is current only for that read. A previous owner window began
   `2026-12-10T08:22:34.966Z` with a `10:22:34.966Z` cutoff; the VMs deallocated
   at `11:00:56.609Z` and `11:00:58.099Z`, about 38 minutes after cutoff. That
   overrun is preserved and attributed to this execution; its schedule was not
   aligned to the hard cutoff. The separate deallocated read at `11:58:38Z`
   does not change the earlier actual stop time.
2. Use the existing allowlisted S4 state path to create a fresh schedule-only
   Terraform plan; the current host is blocked by the storage network rules.
   Verify the exact native schedule plan, notification settings, Terraform
   `operations` window, App host cutoff, delivery/release flags, NSG inventory,
   single operator source, and emergency principal. Stop admitting work by
   early enough to preserve at least 20 minutes for normal drain, restoration,
   and deallocation. Bind the native schedule at least 20 minutes before the
   absolute hard cutoff and allow time for independent emergency deallocation.
   Read back schedules before startup. Emergency deallocation is fallback only
   and does not count as clean drain.
3. Start each same VM once only after the preceding checks pass. Poll both
   instance views every 15 seconds for at most 15 minutes until provisioning,
   PowerState/running, Guest Agent Ready, and no unresolved prior Run Command
   all pass. Do not submit mutating host preparation during readiness. Then run
   and parse a unique read-only guest probe on each role.
4. Inspect actual installed boot-unit graph, storage UUID/LUN/loop/mount and
   reserve, reader capability/source/package hashes, service-user traversal,
   database identity/catalog/history/fences, Journal and pending marker,
   retained backups/CSRs, and all five current certificate subjects/key matches,
   issuer, validity, ownership and modes. Do not restore or delete anything
   until exact file/CSR identity and current use are established. Remove only
   the five uniquely named Dec 10 CSRs if their request and owner match; do not
   remove the parent directory wholesale. Keep private backup hashes/metadata
   in private evidence.
5. Reconcile the exact live failed B operation and retained Job/Pod/CRI state.
   If the Journal, epochs, histories, fences, prior Job exit or unresolved
   commands differ from the approved request, stop before changing state. Use
   production recover with exact B source/digest and retained B operation, as
   enforced by Journal.submit and recovery_request.py. At observed1/1/1, a
   successful seal must remain forward-required until a separate B deployment
   on the same verified epochs reaches1/2/1. Do not request A for the B failure, edit Journal state, clear fences, force migration, or bypass
   a dry-run. Establish fresh same-epoch observations before admission; capture
   the `stopped` RPC's inner reason and observation payload if it fails.
6. Renew the same five client identities only via the existing CSR signer and
   original private keys on their owning hosts. Bind NotAfter to the new
   authorized cutoff and required drain interval. Verify each full subject,
   key/CSR/cert match, issuer, client-auth EKU, actual NotAfter, and scoped
   positive/negative API permissions. Poller keeps only the exact named
   `get configmaps/node-observation` rule in the two `release-rollout` Roles;
   add no RoleBinding or broader permission. Confirm the original active state
   of `astra-node-permits`, `astra-poller`, `astra-activation`, and
   `astra-attempt-secret` is restored after each maintenance batch.
7. Recheck exact A/B/C receipt and private-image retrievability with existing
   credentials, current telemetry storage identity, reader capability and all
   staging deployment request inputs. The Dec 9 HTTPS plan binds a stale source,
   destination and window. Prepare a new single-rule candidate only after the
   authenticated-browser source and current App private address are proven.
   No mutation if either `/32` changes after owner approval.

## Session budget and stop conditions

The consolidated request draft is
[`s2-authorization-draft-20261210.md`](s2-authorization-draft-20261210.md).
Seal the exact schedule plan and current HTTPS bindings before execution. The
historical master directive described recovery and B/C delivery; the current
source-correct sequence is recover exact B → conditional separate B forward
or actually verified B → C. No historical session grant transfers to the takeover.
The new separately bound operation would cover that sequence and unchanged Task
6.2 acceptance. Its ceiling is **120 minutes from first VM start, at most 2
pair-hours and USD 1 incremental spend**, with **at least 20 minutes reserved
for normal drain, restoration and independent deallocation**. Immediate startup
requires a fresh one-session exception to the 12-hour off-time minimum; the
prior exception was consumed. Activity Logs currently show the later
deallocation at `2026-12-10T11:00:58.099Z`; without an exception, the earliest
12-hour point is `2026-12-10T23:00:58.099Z`, only if a fresh check finds no later
activity. Current source disagreement and state-firewall denial must be resolved
before the request is presented as executable.

The historical phase maxima consumed all120minutes and did not reserve the
independent emergency path. They are superseded by the source-only takeover plan
in `openspec/changes/observability-baseline/takeover-handoff.md`: first25minutes
for startup/probes/maintenance, up to35minutes for the three possible protected
B-recovery/B-forward/C requests,15minutes of actual C observations,5minutes for
operator-expiry denial,20minutes normal cleanup,15minutes independent emergency
and5minutes contingency. Bind actual UTC/native/host deadlines and prove the
independent timer before any newly authorized startup. No previous one-shot grant
transfers. Phase gates must preserve all later reserves; uncertainty stops work.

The subsequent acceptance remains unchanged: actual canonical C deployment,
submission-to-persisted-verdict correlation, central App/Judge logs, HTTP/RPC
metrics, both real Grafana dashboards, authenticated Explore, anonymous query
denial, release-bound operator expiry denial, at least 900 seconds of actual
resource/ingestion/query observations, normal application drain, and independently
verified deallocation. Only then may Task 6.2 be completed, progress become 8/8,
OpenSpec be synchronized, and M0-14 be archived.


## December 11 authorized-session preflight (03:35 UTC checkpoint)

The owner supplied a NEW session for December11,07:00–09:00 UTC: existing S2
pair only,120 minutes/two pair-hours/USD1, acceptance stop08:20, native stop08:40,
independent emergency completion08:55 and absolute cutoff09:00. The prior
December10 grant expired unexecuted. No extension or retry transfers here.

The owner separately confirms they will independently operate `.acc1` throughout
07:00–09:00 and remain available through the emergency deadline. The exact
`emergency.py` source SHA256 is
`549a54d98e7c3c4826bb3d4d5e7b90d020a95e8fc7085c14d88fd1e5d24541fe`.
Fresh account checks confirm distinct enabled `.acc4`/`.acc1` principals.
Effective `.acc1` permissions on BOTH exact VMs allow read/instance-view/deallocate
and deny start/RunCommand/write/delete. Its local context is selected for S2.
Actual `emergency.py --observe` returned exit0 and both
`PowerState/deallocated`. No deallocation mutation was exercised.

The reviewed source is restored into dedicated branch
`release/s2-recovery-20261211` from PR122f9770c78, without changing contributor
worktrees. Private session inputs/logs are mode-protected under
`~/.config/astracode/m014-session-20261211-0700/`. Existing schedule-only inputs
are copied with shutdown0840 and startup omitted; no saved plan or apply exists.

BLOCKER: Terraform backend initialization fails while listing blobs with403
`AuthorizationFailure`. Fresh RBAC inspection confirms `.acc4` DOES hold Blob
Data Contributor at the exact S2 container; the S4 state account is public-network
enabled but default-deny/bypassNone with two IPv4 rules. A blocked network path
is consistent with this evidence, not conclusively diagnosed. No firewall,
identity or RBAC modification was performed. Owner/state-operator assistance was
requested to restore the existing authorized state path or supply the sealed
schedule-only plan. No cached/local state or access-key bypass is permitted.

Native schedules have not been changed. Continuous12h off-time must still be
proved by fresh power/activity reads immediately before07:00 startup; current
deallocation is not that proof. Guest/journal/certificate/service/termination
state remains unobserved. No startup, guest command, recovery, deployment,
migration, shutdown mutation or new acceptance occurred. Task6.2 remains7/8.


### Bounded S4 restoration decision and result (03:40 UTC)

The owner subsequently authorized `.acc1` to add exactly ONE verified source/32
on astras4state, preserving all original rules/security, using Entra for the S2
container, reviewing the sealed0840 schedule plan before guarded apply and removing
only the temporary rule. No Shared Key/anonymous/public-default/RBAC expansion or
other-container/VM/unrelated Terraform change is authorized.

Execution stopped BEFORE any rule mutation: two independent HTTPS reflectors
returned different global IPv4 addresses. A direct-TLS check with child-process
proxy exclusions also disagreed. No single source was selected by inference and
no second rule was proposed. The existing `.acc1` Entra operator path to the exact
S2 state Blob also failed, with network-related diagnostic guidance. This does not
prove a safe alternative path exists from this host.

Original storage settings were captured privately and read back unchanged:
networkRuleSet, Shared Key disabled, Blob public access disabled, public-network
setting, minimum TLS, HTTPS-only and OAuth default. No rule was added, so no rule
removal is pending. This is configuration comparison, NOT retained state-lineage
or data verification. No backend initialization/state-lineage check/saved plan/
schedule apply/startup occurred. A stable existing authorized operator connection
or its sealed schedule-only plan is required; requested directly from the owner.
The07:00–09:00 session has not begun and is neither extended nor consumed by a
startup. Abort before startup if the prerequisite remains unresolved.
