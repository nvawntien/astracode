# M0-14 S2 live read-only preflight — 2026-12-10

**No startup, deployment, schedule change, NSG change, workflow dispatch, or
other Azure mutation was performed.** All Azure reads used explicit
subscription `83cf29a4-d5b3-4248-9b87-ee4803a3ae28` where supported. The result is
preparation evidence only; Task 6.2 remains open at 7/8.

## VM identity and current state

The App and Judge resources are in `ASTRA-S2`, Korea Central, and both latest
instance views report `ProvisioningState/succeeded` and
`PowerState/deallocated`.

| Role | VM resource ID suffix | Azure VM ID | Size | Disk/NIC readback |
| --- | --- | --- | --- | --- |
| App | `/subscriptions/83cf29a4-d5b3-4248-9b87-ee4803a3ae28/resourceGroups/ASTRA-S2/providers/Microsoft.Compute/virtualMachines/astra-s2-app` | `1caecf8a-5c37-44c1-9189-517f6ab91ec5` | `Standard_B4s_v2` | NIC `.../networkInterfaces/astra-s2-app-nic`; OS disk `.../disks/astra-s2-app_OsDisk_1_7bbc2cb920654092834c24f7147eefc4`; `astra-s2-app-data` (`.../disks/astra-s2-app-data`) remains at LUN 0 with `deleteOption=Detach`, state `Reserved`, managed by this App VM. |
| Judge | `/subscriptions/83cf29a4-d5b3-4248-9b87-ee4803a3ae28/resourceGroups/ASTRA-S2/providers/Microsoft.Compute/virtualMachines/astra-s2-judge` | `8b66f1d5-679f-40e2-ad5e-7f45ff426d35` | `Standard_B2ls_v2` | NIC `.../networkInterfaces/astra-s2-judge-nic`; OS disk `.../disks/astra-s2-judge_OsDisk_1_57f167bd4a7146b59cf73ec4937f5fe1`; no data disk attached. |

The managed App disk's guest filesystem UUID, mount state, reservation and
telemetry contents cannot be checked while the VM is deallocated. Guest Agent
readiness is likewise not available in the current instance view and remains a
post-start, read-only gate.

## Activity and off-time

Read-only Activity Log queries covered the prior seven days and were refreshed
from `2026-12-10T11:00:00Z` through `13:54:54Z`.

- App last successful start: `08:27:45.2363114Z`; last successful deallocation:
  `11:00:58.0994845Z`.
- Judge last successful start: `08:27:44.3169934Z`; last successful
  deallocation: `11:00:56.6090034Z`.
- No Compute operation appeared after either latest deallocation in the fresh
  interval. Both instance views still reported deallocated.
- All recorded Run Command correlations reached a terminal status. Historical
  failed Run Commands are terminal and preserved; there is no unresolved
  Run Command in the returned Activity Logs.
- The observed continuous off interval was about 2 hours 54 minutes at the
  latest read, below the 12-hour policy. Without a new one-session owner
  exception, the earliest 12-hour point from the later deallocation is
  `2026-12-10T23:00:58.099Z`, subject to a final Activity Log and power-state
  recheck. The previous one-session exception was consumed by the earlier
  attempt.

The deallocation events at 11:00 were attributed to Azure Lab Services, matching
the native DevTestLab shutdown schedule. This was not evidence of a normal
application drain.

## Native schedule and cutoff enforcement

Both `Microsoft.DevTestLab/schedules` are enabled for the exact VM IDs, use
`ComputeVmShutdownTask`, UTC, daily recurrence `1100`, and have notifications
disabled. The active App NSG has no inbound TCP 443 rule. The old operator plan
(`bcec0156…`) is not reusable: it carries the Dec 9 window, source CIDR hash
`8ff872f8…`, and destination hash `0c07b243…`.

The current App private-address hash is `d42b7601…`; the previous approved plan's
destination therefore does not bind the current App NIC. Two source-check
endpoints currently agree on CIDR hash `654b8f6b…`, while two agree on a
different CIDR hash `5203c342…`. The endpoints disagree, so no source `/32` is
selected. These hashes conceal the addresses; only one source `/32` may be used
after the authenticated browser's actual egress is established. The old rule
plan also predates both current bindings and its session dates have expired.

The reviewed Terraform path binds `operations.earliest_start` and `shutdown`,
the exact VM pair, startup-grant expiry, and native schedule readback; the App
activation guard closes work shortly before cutoff. The live `1100` schedule did
not enforce the prior `10:22:34.966Z` cutoff: actual deallocation followed at
11:00. A new approved window must first be reflected in a fresh reviewed
schedule-only plan and the protected App host-window configuration, then read
back. The App guest's current host-window state is not readable while it is off.

## Principal and workflow map

| Responsibility | Verified existing authority |
| --- | --- |
| Read S2 resource, power, schedule and Activity Log state | `.azure` and `.acc1` resolve to the same user principal; it has subscription `Reader` and the scoped `AstraCode S2 emergency VM deallocation` role. |
| Emergency deallocation | The same principal has a resource-group role limited to VM read, instance-view read, and `deallocate/action`. This principal differs from `.acc4`; the emergency command was not exercised. |
| Reviewed S2 infrastructure plan/apply (startup, schedule, and the narrowly scoped NSG change) | `.acc4` is `Owner` at S2 subscription scope. This is broad authority; no narrower existing S2 writer was found. Its use must be explicitly included in the consolidated authorization and restricted to the reviewed plan. |
| Terraform state for `s2-tfstate` | `.acc4` has `Storage Blob Data Contributor` at the exact state container. The storage account's public network access is enabled but its firewall is `defaultAction=Deny`, has one IP rule and no private endpoint/VNet path. The current host egress does not match that rule; Blob List failed with the storage network-rule error for `.acc4` and `.azure`. Do not add this host or broaden the storage firewall. |
| Protected deployment | `s2-delivery` uses OIDC and the existing `astra-s2-delivery` managed identity. Its custom role grants VM read and Run Command on App only; it has no Judge scope. The workflow requires `main` and first attempt. The environment requires a reviewer (`nvawntien` or `bmngxn`); `M013_DELIVERY_ENABLED` is currently `false`. |
| Other retained profiles | `.acc2` is in a different tenant; `.acc3` and `.acc5` do not list the S2 subscription. None is a substitute for the verified S2 roles above. |

No current protected Terraform apply workflow or local initialized Terraform
state/input bundle is present in this checkout. The current machine cannot read
the S2 state Blob because of its existing firewall. Therefore a fresh
schedule-only plan cannot be generated or sealed here without changing a
security boundary. The existing reviewed plan must be produced through an
already-authorized network path to `astras4state/s2-tfstate`; no new account,
network allow rule, or alternate apply mechanism is proposed.

## Consolidated request readiness

The exact release/recovery sequence remains A recovery only if fresh state
allows it → conditional durable-proof-bound B forward if required → actual B
verification at schema 1/2/1 → unchanged canonical C. The retained B operation
to reread is `55da224d-4e09-405c-953d-ffecd3a407b3`. The protected workflow,
existing smoke/browser/resource scripts, 900-second observation requirement,
20-minute cleanup reserve, USD 1 incremental cap and two pair-hour ceiling are
unchanged.

The consolidated authorization request is **not yet ready to submit** because
two exact bindings remain unresolved:

1. The reviewed Terraform schedule-only plan and host-window binding cannot be
   produced until the existing state-backend network path is available.
2. The operator egress checks disagree, and the old App destination binding is
   stale. Do not guess the browser source or silently change the destination.

After those two facts are resolved, the single owner request must bind the
current exact plan and candidate release, authorize any necessary one-session
off-time exception, and cover the entire 120-minute session from first start,
with a 20-minute cleanup reserve, the USD 1 cap, corrected cutoff schedules,
the one App-only HTTPS `/32` rule, protected Environment approval, recovery,
deployment, acceptance, restoration, normal drain, and independent
deallocation. No startup is authorized by this read-only preflight.

## Fresh read-only refresh at 2026-12-10T14:01:47Z

This refresh used the restored profiles with the explicit S2 subscription. It
supersedes the 13:54 state snapshot above for current-state decisions; it does
not supersede or rewrite the historical operation evidence.

- `.azure` and `.acc1` resolve to the same signed-in principal
  `925725b9-bd7e-445e-8622-686d8d1e727b`. It has subscription `Reader` and the
  resource-group-scoped `AstraCode S2 emergency VM deallocation` role, whose
  actions are exactly VM read, VM instance-view read, and VM deallocate. The
  constrained role is not a general writer. `.acc4` resolves to principal
  `609a0452-ccd0-48b3-9245-32cd08d7ce31` and has subscription `Owner`; it is
  the existing broad S2 mutation principal. `.acc2`, `.acc3`, and `.acc5` do
  not expose this subscription. The existing delivery identity remains
  `AstraCode S2 App guest delivery` on App only, with VM read and Run Command
  actions; it is not a Judge credential.
- Both VM IDs and provisioning states are unchanged and both report
  `PowerState/deallocated`. Their instance views return no Guest Agent record
  while deallocated. Current App private-address SHA256 is
  `d42b7601e670ad09e92d9274a8210ad417f158c3f79ab644414f1462c44a083a`.
- Activity Log results refreshed from 10:00Z through 14:01:47Z show only the
  previously recorded correlated deallocation operations after the 11:00
  shutdown; no later VM Compute activity was returned. The App has been off
  `10,848.900516` seconds and Judge `10,850.390997` seconds at this read. The
  12-hour point is `2026-12-10T23:00:58.099Z` based on the later App
  deallocation, conditional on another fresh read showing no intervening
  activity. The prior one-session exception is not treated as active.
- Both exact schedules remain enabled, `ComputeVmShutdownTask`, daily UTC
  `1100`, notifications disabled. The previous 10:22:34.966Z cutoff was not
  enforced by those schedules; deallocation occurred around 11:00Z. The App
  NSG still has no inbound TCP 443 rule. No replacement cutoff is in effect.
- Fresh public-egress checks now return three matching endpoint results with
  bare IPv4 SHA256 `daf4a5fda2b454bbb5d4178f3ad59b4e69883760b136612ab565d662dd457814`
  and one different result with SHA256
  `7d1f51af965f60d82e9cc4741ac7be0d106d2ce87dcfe913d3756435f45241c5` (bare IPv4).
  Neither result proves the egress used by the authenticated operator browser;
  no source is selected. The old approved rule plan has a stale source,
  destination and session window.
- `.acc4` cannot read the S4 storage account management resource. Its attempted
  Blob List against the existing state container is denied by the storage
  network rules. No state firewall, ACL, profile, or alternate path was
  changed. Consequently a current schedule-only Terraform plan still cannot
  be generated or sealed from this host.

No Azure mutation, Run Command, workflow dispatch, or startup was performed in
this refresh.

## Final read-only status refresh at 2026-12-10T14:09:39Z

The final check reconfirmed both exact VM IDs provisioned and deallocated and
the App disk attached as LUN 0 with `deleteOption=Detach`. Activity Logs through
14:09:39Z showed no VM Compute activity after the 11:00Z deallocations. At this
read, App had been off `11,320.900516` seconds and Judge `11,322.390997`
seconds; the no-exception 12-hour point remains `2026-12-10T23:00:58.099Z`,
subject to another final read.

Both native schedules remain enabled at 11:00 UTC with notifications disabled.
The App NSG readback has no inbound TCP 443 rule and retains its inbound deny
rule at priority 4096; the Activity Log showed no App NSG operation after the
VM deallocation. Fresh egress probes now split two-to-two between the same
source hashes `daf4a5fd…` and `7d1f51af…`; neither establishes the authenticated
browser source. The App private-address hash remains `d42b7601…`.

No Azure mutation, startup, or deployment occurred through this final refresh.

## Master directive follow-up

The owner subsequently authorized one attended two-hour session and a narrowly
scoped state-only operator IPv4 correction. The S4 `.acc1` management principal
can read the state account, and the prior private bootstrap inputs and initialized
root exist under `/home/vantien/.config/astracode/m013/`. They require current
state and source reconciliation before use. The existing state account has
default-deny networking, Shared Key and anonymous Blob access disabled.

Actual Playwright Chromium requests to four reflectors produced two different
egress addresses; no source for the App public-IP destination was established.
The hashes `daf4a5fd…` and `7d1f51af…` above describe bare IPv4 strings; their
corresponding `/32` hashes are `5203c342…` and `654b8f6b…` respectively. Do not
substitute one representation for the other in a reviewed plan. The storage
connection's actual egress also remains unproven. No storage rule was changed.

The former phase maxima sum to the full 120 minutes without contingency, and
the previous draft contained conflicting native shutdown deadlines. The native
deadline must precede the absolute cutoff, with time for the independent
emergency path. `infra/azure/lifecycle/emergency.py` with `.acc1` has a
15-minute polling deadline; its `--observe` mode independently confirmed both
VMs deallocated in this follow-up. The old `start.py` hard-codes expired
bindings, and its companion deallocation script depends on successful normal
cleanup; neither establishes a standalone hard-cutoff watchdog. The browser
fixture also requires grant expiry after its observation period and at least
15 minutes before its shutdown value. Establish a consistent executable
timeline and cutoff mechanism before consuming the single authorized startup.
