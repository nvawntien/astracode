# Live read-only S3 preflight result — task 1.1 STOP

## Exact approved attempt

Orchestrator explicitly approved replacement plan
`a4e8b6228c84ec4c5e9fa9ee7d2621cdca36d3998525ced4a177e5f5e2b822fb`,
documentation HEAD `a99a1fa2b7028b0153432240a59429f6b86ff5a0`.
The exact private approval/window record replaced the December 7 window for the
same single remaining attempt; it is consumed. No automatic fallback or retry.
Actual operating slice: December 6 14:15–15:00 UTC; dispatch 14:15–14:20,
ARM300s + guest/access120s + readonly authority180s, overall600s; separate managed
activation600s unchanged. Cleanup immediate/by14:30, targetoff14:40, hardend15:00.

Fresh prechecks passed at **14:14:37 UTC**: original deallocated instance identities,
actual >=12h daily off-time, cost controls, no unresolved operation, exact enabled
18:30 UTC native schedules/notifications and existing independent cleanup authority.
Both already had12h25m36s off before the first startup today. No off-time waiver,
new grant, resource, native schedule or budget change. The earlier daily-policy
correction is documented in earlier-preflight-plan.md; no canonical policy edit.

| Executed check | Actual result |
|---|---|
| Startup dispatch | **14:15:20 UTC**, inside approved bounds |
| ARM completion | **PASS** within300s; both Running/provisioning Succeeded |
| Guest agent/protected read access | **PASS** within120s after ARM; both agent success and expected root/S3/node-role replies |
| Read-only guest authority | **STOP**; no successful owning-connection/authority evidence |
| Existing protected inputs | Retained App mount, S3 slot, root-owned bootstrap profile and expected section verified |
| Owning PG probes | Each of Auth, Problem, Submission returned **psql status2**, without verified DB/system identity, superuser/control/read/history results |
| Cleanup began | **14:20:13 UTC**, immediately on failed attestation |
| Final cleanup | **PASS at14:22:52 UTC**: both actual VMs deallocated and all operations terminal |

The approved fixed probe retained status2 for each connection but did not return
individual psql stderr. That evidence cannot distinguish endpoint readiness,
connectivity, credentials or another connection error; it does **not** prove a
SQL permission denial or justify a grant/repair. No successful authority, migration,
inventory/provenance PASS, live content assertion or overall staging acceptance
is claimed. Protected access PASS does not complete task1.1.

No operator DB write/freeze/termination/disruptive lock, migration/import, new
credential/grant, candidate install, publication, deployment, merge or archive.
Existing admission/leases/epochs/recovery and premium guards were not changed.
Official testcase payloads were not read. No completed disposable suite repeated.

## Operator escalation and precise remaining input

The private packet contains bound targets, actual stage outputs, retained original
correlations, current evidence hashes and cleanup result. It is routed into the
existing protected operator handoff record; no raw evidence or credentials is
published. The remaining action is existing-operator read-only diagnosis of why
all three configured bootstrap connections failed, not an automatic restart.

Existing S3 operator permission read lists Support ticket write; current Support
service catalog was read using that same profile and a matching Linux VM service
was found. No privilege or CLI extension was installed. **No Azure Support ticket
has been submitted:** no explicitly approved native support contact profile was
available in the protected operator records, and applicable existing support-plan
entitlement remains to be verified. Do not fabricate contact data, repurpose alert
recipients, buy a support plan or widen authority to fill that gap.

The existing authorized Azure operator must use its approved native contact and
existing entitlement to submit/route the private packet, or provide the approved
contact through the protected operator path. Do not put contact/credentials or real
infrastructure identities in this public PR/chat. The API requires contactDetails:
[Azure Support create contract](https://learn.microsoft.com/en-us/rest/api/support/support-tickets/create?view=rest-support-2024-04-01).
No case number, repair or external response is invented. The packet explicitly
withholds additional diagnostic-access consent and is marked NOT_SUBMITTED.

Task1.1 and all ten tasks remain unchecked. The genuine owning DB identity and
existing freeze/lock/old-session capability prerequisite is unmet. Tasks1.2–3.2
retain their authorization, but cannot begin unsafe implementation past that STOP.
No Gate2 request. Any further power/diagnostic attempt requires a new exact bounded
authorization; neither the consumed replacement nor the old future window permits it.

## Evidence and verification

Private operator commands: pinned preflight_operator.py `--precheck`/`--execute`;
fixed existing protected readiness/authority probes; exact-target Azure instance,
activity, schedule, permissions and budget reads; scoped Support permission/catalog
reads. Raw stdout/stderr, approval/plan, phase-response timestamps, uncertain cleanup
snapshot, final result, support handoff and hashed index remain outside Git.
Private logs record the driver exit1 as the intended failed-attestation STOP,
not a test PASS. Delayed terminal-event readback was retained separately before
final cleanup PASS.

Exact source-head CI and OpenSpec at a99a1fa passed (runs47659405321/47659405318).
This result update changes documentation only. Strict change/all OpenSpec and
whitespace checks validate the update; no runtime or completed disposable suite
was repeated. Latest inspected develop0855e6b; #84 067b049, merged#88 269e27c,
#89 3ce3892 (documentation/contracts merge only in its latest delta). No imports or
other worktree edits; preserve schema/outbox, correlation/lifecycle and M1-04 no-gap
boundaries. Installed baseline hashes are private observations, not approval to install.
