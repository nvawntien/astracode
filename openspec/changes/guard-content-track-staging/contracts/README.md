# Private content-track staging checkpoint draft

**BREAKING operator activation behavior:** track-aware releases require current
inventory/provenance and Problem proofs before privileged serving admission.
**NON-BREAKING public wire:** no REST, protobuf, gateway or event change. The
existing GetProblem field 6 and exact identifiers remain authoritative.

`inventory-receipt.schema.json` specifies an issuer-produced result, never a
caller-supplied success flag. The existing root-only operator path installs
actual owning exports and independently approved M1-03 provenance. No database
credential, SQL, file path, token, actual title or testcase content crosses the
poller RPC. A fixed operation directory contains regular protected files; issuer
hashes them and verifies current challenge/quiescence, existing M1-03 manifest,
release and approval before producing the receipt. Missing/extra/invalid input,
wrong owner/mode/symlink, stale review, expired operation or changed identity fails
closed. Runtime permission cannot be obtained by presenting a schema-valid JSON.

The unchanged M1-03 provenance format in `scripts/content-track-inventory/README.md`
remains the external content review record. The new receipt binds it and the
actual snapshot hashes to operation/source/release/config/node/database/schema
identities. `review_reference` must resolve to independent explicit approval of
the exact provenance digest; owner/operator review provenance is not automatic
GitHub approval or model self-review. Operators must not compute a digest and
pretend that computation is independent approval.

The existing activation service/poller peer restrictions are retained; new fixed
checkpoint actions reject unknown fields and caller identities. The receipt's
`decision=PASS` is issued only after verification, is private evidence and carries
no independent admission authority outside the current issuer operation. Reset
proof on revoke/restart/recovery. The Problem proof additionally binds the current
Pod/image/config/node and exact `dsa` result; missing/unsupported field 6 denies
startup rather than selecting a fallback.

All operator/RPC actions remain draft pending independent Gate 1. No role grant,
public endpoint, generic command executor or entitlement claim is introduced.


`problem-proof.schema.json` is the issuer-produced consumer-start barrier result.
It binds the current inventory receipt, Problem Pod/image/config/boot, fixture ID,
exact DSA track and normalized execution limits. The private probe uses the
pre-approved fixture tester identity as User; no Moderator/Admin/owner fallback.
GetProblem has no count/visibility field: count/version verification remains in
GetTestCase, and the non-owner learner request must pass existing publication
checks. Positive schema shape alone cannot establish readiness or authorization.

| Private action draft | Allowed input | Result / denial |
|---|---|---|
| inventory challenge/export (root operator helper) | exact current operation only; all paths/queries/owning targets fixed by protected config | private snapshots and challenge; refuses wrong slot/DB/phase/UID/mode/window |
| install reviewed provenance (root operator helper) | exact current operation, provenance digest and immutable independent review reference; content from fixed protected staging directory | atomic installation, no manufactured approval or PASS |
| inventory (existing poller-to-issuer channel) | existing bound operation ticket only | issuer recomputes current private evidence; PASS receipt or existing RecoveryRequired; no caller hashes, SQL or paths |
| verify-problem (same channel) | existing bound operation ticket only | fixed private probe and observed runtime binding; current Problem receipt or RecoveryRequired |
| admit/refresh/revoke (existing channel) | existing narrowed workload/operation inputs | preserve old checks plus required proof; no authority from an attached receipt or caller flag |

Root peer checks and existing poller/issuer identities remain mandatory. Unknown
fields/actions/peers are denied; deadlines remain bounded by the existing
operation and approved window. These additions are private privileged-interface
drafts requiring review, not implemented endpoints or expanded permissions.
