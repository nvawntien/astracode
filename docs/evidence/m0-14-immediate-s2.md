# M0-14 immediate S2 delivery — stopped at retained-template mismatch

**Task6.2 remains OPEN, progress7/8. No canonical C deployment or archive.**

The owner explicitly waived only the minimum12-hour continuous off interval for
this one session and separately approved bounded source refresh between two
verified operator egress hashes, with one `/32` active at a time. See the
[exceptions](m0-14-immediate-s2/owner-exceptions.json) and
[actual window](m0-14-immediate-s2/window.json). One startup per role was requested
2026-12-09T12:25:03.886844Z; absolute cutoff14:25:03.886844Z. No further startup,
reboot, workflow retry, deployment or publication was performed after failure.

## Accepted source and actual pre-admission results

PR115 reviewed headcb47482ef4b6097aa9078a6ff5e59a8683d3fbc2 merged at
596f65f87255a6c98dd5faaa9c767a42d0668b3f,12:10:54UTC. The
[actual merge tree equals the reviewed tree](m0-14-immediate-s2/pr115-merge-provenance.json).
Its prior exact-head hosted result remains19successes/three intentional skips;
actual tested mergea998c3f61b21bacdedae8d5450113f0b8911cd30. Session
[quick baseline](m0-14-immediate-s2/baseline.json) passed. No accepted native
campaign, complete suite, release build or publication was repeated.

Both actual installed boot graphs passed. Reader source
1a8bebcc5e8214e9a048244e06bdd44ccfe9d307 / package SHA256
79cd19a0d54d553c611828967086ac0fec611f8bdfeab2e4e1fd89fba90f585f was installed
on both roles through the unchanged quiescent installer. The corrected retained
mount and verifier started with the expected UUID and fixed4GiB filesystem.
Only the reviewed B digest was preloaded before activation startup.

All five existing scoped clients were renewed with their original full subjects,
keys, issuer, endpoint and file ownership/modes, actual expiry14:11:59UTC (before
14:14 cap). Twenty positive/negative permission checks passed; signing changed no
RBAC. Public C RBAC includes the approved named observation GET, with no general
Secrets access. See [App](m0-14-immediate-s2/app-renewal.json),
[Judge](m0-14-immediate-s2/judge-renewal.json),
[fresh observations and opened window](m0-14-immediate-s2/window-opened.json).

Fresh owning histories were exactly1/1/1. Existing App managed credentials
retrieved exact A, B and C receipts, including the previously outstanding separate
B post-publication GET. The existing registry credential retrieved the exact
private MinIO and C bundle manifests. See
[receipt/registry proof](m0-14-immediate-s2/release-preflight-summary.json):

| Release | Source | Bundle |
|---|---|---|
| A, strict V1 /1/1/1 | a72fb5ba40162e6bdba34276846125b90d73c131 | sha256:7c6b2602128242e68ab15f5e86e3017d5b1cf199090dcc5a5654e876cc612179 |
| B, strict V1 /1/2/1 | 0855e6bb8cf66af1484294952048c0170c427dc7 | sha256:b79f0f041eb1a6d86015d546371cdd552c5c381e4a2ea63bfd9b040fecd3ad78 |
| C, V2 /1/2/1 | 55d867396df0a3d3a1d5d6f961d7ed1f860d9214 | sha256:21ed38e2b8d33414d1edabed2b19f3bc169e4f69ead6fdcae486d436da1bdb6e |

The exact single-source App TCP443 rule was installed and read back; all other
rules remained unchanged. Operator runtime secrets were delivered by the scoped
secret-loader and a protected roster was installed. **No operator grant or
authenticated browser use occurred.** The browser-used egress candidate therefore
remains unverified, rather than accepted from public-IP lookup alone.

## Confirmed failure and accountability

Protected recovery [run48306264555](https://github.com/nvawntien/astracode/actions/runs/48306264555)
used mainEC92 and first attempt, with the actual delegated owner Environment
approval. It bound exact retained operationaff6… and accepted a new recovery
operationb0734585-2821-401f-8d5f-54dae1ea2bb1. The poller then failed; the host
reported recovery-required and the workflow correctly refused a missing successful
guest delivery result. See [request](m0-14-immediate-s2/recover_A-workflow.json),
[journal](m0-14-immediate-s2/journal-after-recovery.json),
[hosted failure](m0-14-immediate-s2/hosted-recovery-failure.log).

**The execution preparation was incorrect.** Codex's broad public C partition
apply replaced retained core approved PodTemplates with unbound render images and
configuration names before A recovery could retire the old controllers. Removing
Deployments from the second preparation apply did not prevent that template
replacement. This is an operational preparation defect, not evidence that the
admission policy or the frozen monitoring implementation should be weakened.

A production-path **read-only server dry-run** of the required Judge scale-to-zero
reproduced the actual rejection:
`variables.p.containers == variables.approved.containers`.
The retained Deployment/reference differences are its two container images and
configuration-volume name. The template remained closed. See
[original denial](m0-14-immediate-s2/recovery-scale-proof.json),
[difference paths](m0-14-immediate-s2/recovery-template-diff.json), and
[recovery stage](m0-14-immediate-s2/recovery-stage.json).
No schema advance or B/C deployment occurred. No journal field was cleared or
successful completion manufactured. Historical clean-drain remains false.

## Focused offline correction and remaining prerequisite

[select_infrastructure.py](m0-14-immediate-s2/select_infrastructure.py) accepts
only the exact previously verified public C partition SHA256a5316674… and emits
144 public infrastructure objects. It preserves **all retained core PodTemplates,
core Deployments and live node permit/observation maps**. Only the four new
monitoring reference templates and zero-replica controllers are selected; their
activation must remain closed. No Secrets/Jobs, source ranges, image locks,
authorization, permit expiry or production code are changed.

Five [focused regressions](m0-14-immediate-s2/selection-regressions.log) pass against
the actual C packet: the old Judge-template replacement is reproduced; corrected
selection preserves retained bindings/state; all four monitoring controllers are
closed; runtime secrets/jobs/maps are excluded; changed input bytes are refused.
The [offline output identity](m0-14-immediate-s2/selection-verification.json) is
recorded. **This correction has not been executed on S2.** The original public
packet and unsanitized management outputs remain protected locally; no fabricated
runtime receipt is used by these tests.

An [exact A-bound restoration plan](m0-14-immediate-s2/retained-A-restoration-plan.json)
is now prepared offline, SHA256ce36777d4c0f8d73c99fcfb6e236bb36d09cd696d9def4b82c5a84607ead5fdf.
Its seven closed references are derived from the real A receipt and Git source, with
the reproduced staging render digest equal to the canonical receipt, and use
the production image/configuration binding helpers. The
[offline generator](m0-14-immediate-s2/prepare_retained_restoration.py) reproduced
the exact output bytes with pinned kustomize5.7.1; it performs no S2 operation.
All seven targets fit the existing activation identity's named get/patch RBAC.
The other five backing-store/bootstrap references are
[byte-identical between A and the applied C packet](m0-14-immediate-s2/backing-reference-comparison.json)
and need no patch. An initial unexecuted twelve-reference draft was narrowed
accordingly; no additional privilege is proposed. See
[offline restoration verification](m0-14-immediate-s2/restoration-verification.json).

That plan requires review before a later separately authorized session: validate
current persisted references against the recorded failed C preparation or exact A,
patch only through the existing scoped activation identity with resourceVersion
conditions and activation closed, compare retained controllers to exact A, and
require read-only server dry-runs of all retirement patches before window admission.
Merely using the selector does not repair those already persisted references.
The failed operation must remain bound; existing new-boot recovery checks still
apply. No same-boot reset, journal editing, new VM boot or automatic retry is
authorized. **Live restoration and its dry-runs are NOT PASSED.**

## Actual cleanup and acceptance boundary

Both hosts' protected units stopped; all five original kubeconfigs and both
original host settings files were restored. Five owned CSRs were removed. The
temporary operator secrets/roster and exact HTTPS rule were restored/removed;
both flags are false. Original native shutdown schedules, notification settings
and targets were restored after deallocation. Retained data, telemetry filesystem,
new reader installation and failed operation were preserved.

Normal guest OS shutdown was observed on both roles. Independent emergency
principal deallocation and a separate startup-operator readback confirmed both
**deallocated at13:12:46.099105UTC**, before the cutoff. See
[OS shutdown](m0-14-immediate-s2/normal-os-shutdown.json),
[independent deallocation](m0-14-immediate-s2/independent-deallocation.json), and
[final restoration](m0-14-immediate-s2/final-safety.json).
Conservative elapsed pair runtime2862.212261s /0.795059pair-hours; retail compute
estimateUSD0.2067. Actual Azure billing is unverified and retained-resource costs
are excluded. **Normal OS shutdown does not prove authoritative application drain**;
that marker remains false. Final owning histories remain1/1/1.

Task6.2's C submission-to-verdict correlation, HTTP/RPC metrics, dashboards,
Explore, operator expiry,15-minute observations and clean application shutdown
are **NOT PASSED**. No8/8 or archive. All accepted7/8 evidence, M0-13 failed/deferred
obligations and deferred reliability/capacity work remain unchanged.

## Deterministic runbook follow-up — guest agent unavailable

PR117's accepted exact head and all17 required checks were verified before its
administrative merge. Merge commit:9b3c1f7c8d50c3232a1ebafde2b6aee426d8beb6.
The exact reviewed seven-reference restoration plan hash remained
ce36777d4c0f8d73c99fcfb6e236bb36d09cd696d9def4b82c5a84607ead5fdf.

Under the owner's new one-session authorization, fresh independent power/activity
checks showed both VMs deallocated with no intervening VM start/restart/redeploy/write.
The owner-authorized one-time off-time exception was recorded. Startup was requested
once per role at14:54:47.106778Z and14:54:48.076457Z; hard cutoff16:54:04.543601Z,
native shutdown deadline16:44:04Z, normal shutdown target16:34:04Z.

Both Run Command invocations timed out after240 seconds while the Azure guest agent
reported `ProvisioningState/Unavailable` / “status blob ... not yet populated.”
Activity records remained Started/Accepted when checked. The host-preparation script
returned no `ASTRA_HOST_PREPARED` result, so whether its guest-side actions completed
is **unknown**. No duplicate command or guessed restoration was issued. The
protected delivery window was never opened; no recovery, deployment or workload
admission occurred. The NSG rule was not changed; both delivery/publication flags
remain false. Original daily shutdown schedules were restored and read back.

Both VMs were deallocated through the existing separate emergency principal and
independently read back at15:00:06.063528Z. This emergency stop does not establish
application clean drain; `clean_drain` remains unconfirmed and the retained failed
operation remains the recovery target. No automatic restart, replacement or retry
was made. See [the recorded attempt](m0-14-immediate-s2/deterministic-runbook-attempt.json).

Task6.2 remains OPEN at7/8. No S2 acceptance or archive is claimed. Guest-side host
settings, boot/readiness and retained journal state need fresh read-only verification
before another startup; the owner authorized exactly one session and that session is
spent. No new session or startup authorization is inferred.
