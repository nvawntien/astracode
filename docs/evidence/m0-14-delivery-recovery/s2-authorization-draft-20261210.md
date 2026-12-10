# M0-14 final S2 session authorization — draft, not submitted

**Status: NOT READY FOR OWNER DECISION. No S2 startup, deployment, or Azure
mutation is authorized by this draft.** It consolidates the operation so one
later owner decision can bind the exact plan and window after the two missing
offline bindings below are resolved. Guest-side values remain explicit live
gates; they must not be treated as PASS before inspection.

## Exact delivery target

- Accepted implementation develop checkpoint:
  `9b3c1f7c8d50c3232a1ebafde2b6aee426d8beb6`.
- Canonical C remains source
  `55d867396df0a3d3a1d5d6f961d7ed1f860d9214`, bundle
  `sha256:21ed38e2b8d33414d1edabed2b19f3bc169e4f69ead6fdcae486d436da1bdb6e`.
- Published bridge B remains source
  `0855e6bb8cf66af1484294952048c0170c427dc7`, bundle
  `sha256:b79f0f041eb1a6d86015d546371cdd552c5c381e4a2ea63bfd9b040fecd3ad78`,
  owning schemas 1/2/1.
- Historical A source, which cannot replace B as the retained recovery release:
  `a72fb5ba40162e6bdba34276846125b90d73c131`, bundle
  `sha256:7c6b2602128242e68ab15f5e86e3017d5b1cf199090dcc5a5654e876cc612179`.
- Re-read the actual retained failed B operation
  `55da224d-4e09-405c-953d-ffecd3a407b3`. Production requires recover B with
  exact B source/digest, even if fresh histories remain1/1/1. If recovery returns
  `forward-required`, require its complete durable sealed B-bound proof and
  matching epochs, then dispatch the separate B forward operation on those
  same epochs. Verify actual B at 1/2/1 before deploying unchanged C. Never
  edit Journal state, infer a proof, force a migration, or bypass admission.

## Proposed bounded session

- Target only existing App VM `astra-s2-app` (`1caecf8a-5c37-44c1-9189-517f6ab91ec5`)
  and Judge VM `astra-s2-judge` (`8b66f1d5-679f-40e2-ad5e-7f45ff426d35`) in
  subscription `83cf29a4-d5b3-4248-9b87-ee4803a3ae28`.
- One attended session, maximum 120 minutes from the first VM start request,
  no more than two pair-hours and USD 1 incremental spend. Stop admitting
  acceptance work by `T0+80m`; preserve20minutes for normal drain/restoration,
  then15minutes for the independent emergency path and5minutes contingency.
  Native shutdown targets `T0+100m`, before the absolute `T0+120m` cutoff. The exact
  absolute cutoff and native schedules must be sealed to the selected `T0`
  before startup.
- Without a fresh one-session owner exception, earliest start is
  `2026-12-10T23:00:58.099Z`, only after final power/activity reads prove
  continuous off-time. The prior exception is not carried forward. A fixed
  session window cannot be named until the schedule plan is generated and
  current state is rechecked.
- Start each VM once. Wait up to 15 minutes for successful provisioning,
  `PowerState/running`, Guest Agent Ready, and no unresolved Run Command; then
  require successful read-only guest probes on both roles before any
  maintenance. Reconcile uncertain prior host commands by inspecting actual
  settings and files first; do not replay from client timeout alone.
- Reuse the accepted host-reader archive, maintenance helper, canonical
  receipts, images, storage and existing protected release machinery. Verify
  current reader capability, App LUN/UUID/reserve, retained database and
  operation histories, unit states, previous CRI/job evidence, certificate,
  CSR, backup and kubeconfig identity before acting. Renew only existing
  scoped identities on their existing keys through the authorized signer;
  validate exact subjects, expiry through cutoff, key match, issuer, EKU and
  positive/negative RBAC. Restore prior service state and clean only
  uniquely identified owned temporary CSRs.
- Use existing protected workflow inputs and approvals. The `.acc4` principal
  (`609a0452-ccd0-48b3-9245-32cd08d7ce31`) is S2 subscription Owner; its use is
  restricted to the exact reviewed S2 plan and approved temporary rule. The
  `.azure`/`.acc1` principal (`925725b9-bd7e-445e-8622-686d8d1e727b`) is the
  read/emergency-deallocation principal, not the general mutation principal.
  The existing `astra-s2-delivery` identity is App-only Run Command via the
  protected OIDC workflow. Include the already authorized owner-account
  approval of the existing protected S2 Environment in this same operation.
- A single App-only HTTPS rule may be included only after a fresh sealed plan
  binds exactly one verified operator-browser source `/32`, the current App
  destination `/32`, TCP 443 and the approved priority. Preserve dedicated
  operator mTLS, source restrictions, separate release-bound expiring
  authorization, Grafana authentication, private ClusterIP backends, and
  removal of the temporary rule during cleanup. No SSH, Kubernetes API or
  direct monitoring ports; no new paid infrastructure.
- Acceptance remains the frozen Task 6.2 scope: actual submission through
  persisted verdict; central App/Judge logs; HTTP/RPC metrics; both dashboards;
  authenticated Explore with filters/correlation; anonymous query denial;
  operator expiry denial; at least 900 seconds of ordinary resource,
  ingestion and query observations; normal application drain; restored flags,
  access and schedules; independently verified deallocation by the cutoff.
  Only genuine successful evidence can close Task 6.2 and permit 8/8/archive.

## Unresolved exact bindings; do not start until resolved

1. **Schedule and cutoff plan:** S2's prior enabled schedules remain at 11:00Z
   and missed the previous 10:22Z cutoff. The S4 Terraform state blob is
   reachable only through its existing network allowlist. `.acc4` is S2 Owner
   but its current Blob List is denied by the S4 storage firewall; it also
   lacks S4 storage-account management read. This host has no local initialized
   state. Generate and review the schedule-only plan through the existing
   allowlisted state path. Do not widen the storage firewall or use an
   alternate apply route.
2. **HTTPS source and destination:** the old approved plan is expired and both
   bindings are stale. The latest four egress probes split two-to-two; none
   proves which `/32` the authenticated browser will use. Obtain the browser's
   actual egress and bind it with the current App NIC address in the new
   single-rule plan. Do not guess, combine sources, or apply the old plan.
3. **Time:** the fresh 14:09:39Z read found both VMs deallocated for about
   three hours, below the 12-hour policy. Unless a future owner decision grants
   a one-session exception, wait until the listed earliest point, then repeat
   the Activity Log and power checks. No such exception is requested or
   implied by this draft.

Once those exact plan/source/window identities are available, replace this
draft with one complete owner request bound to their hashes and selected UTC
window. The request will include the same release identities, principals,
protected approvals, budget, staged workflow, acceptance, restoration and
shutdown scope above. No owner decision or execution is solicited by this
preparation record.
