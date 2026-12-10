# M0-14 takeover — source preparation and remaining acceptance

**Task 6.2 remains OPEN, 7/8. Execution is not authorized by this packet.**
The current assignment transfers source inspection/preparation only. Every earlier
one-shot startup, source-rule, guest-maintenance and deployment grant retains its
original owner/source/window; none transfers here. No Azure query/mutation, guest
command, startup, protected dispatch, migration or deployment was performed.

## Preserved inputs and current evidence

| Input | Exact checkpoint and disposition |
| --- | --- |
| Foundation PR95 | `49c510288c2febb0ce2744d32c7ace3dd31f5ef2`, frozen. Accepted implementation/QA/CI are not repeated. Required cross-tool/human Gate2 is being resolved by the Orchestrator. |
| Published M0-14 follow-up | PR118 `f2cdf171bc4b12b45d7f912a33a3915d4138c9a1`: December 9 guest-agent failure and independently observed stop. Historical, not the latest retained operation. |
| Newer local committed preparation | `8ce23273ae3fad40e82d48d5e7908f30531085a3`: later B failure, December 10 preflight, guest helpers and synthetic tests. Preserved through merge `f485cdc4`; original worktree unchanged. |
| Corrected maintenance source | `ea08a10cc8cf4e475c2ae0d5363566bbb20b65b1`: inherited helper, strict integer budgets and minimum 1,200-second cleanup reserve; 23 synthetic tests pass. Hosted registration added. No guest use or operational acceptance. |
| Actual failed protected B workflow | `48346408797`, main `ec92d937f024acf8a7858a2a72ab4a3fcb72edbb`, failure. Retained operation `55da224d-4e09-405c-953d-ffecd3a407b3` must be re-read. |
| Accepted host reader | Source `1a8bebcc5e8214e9a048244e06bdd44ccfe9d307`; archive `docs/evidence/m0-14-delivery-recovery/host-readers.tar`, SHA256 `79cd19a0d54d553c611828967086ac0fec611f8bdfeab2e4e1fd89fba90f585f`. Historical format1, V1/V2 support. |
| Historical A restoration plan | SHA256 `ce36777d4c0f8d73c99fcfb6e236bb36d09cd696d9def4b82c5a84607ead5fdf`; seven existing named references. Not permission to restore A over a later B operation or unknown state. |

The original feature worktree remains at `5b2adc69`, with untracked `az` and `jq`
untouched. The preparation worktree remains at `8ce23273`, with its two uncommitted
`guest_identity_probe.py` lines and generated caches untouched. Those additions
are excluded from the sealed committed helper source. Do not execute untracked
stubs or silently include dirty files in a guest payload. No worktree was reset,
cleaned, pruned or overwritten.

The newest committed readback is December 10 14:09:39 UTC: both exact VMs were
deallocated; last recorded stops were App 11:00:58.099 and Judge 11:00:56.609 UTC.
This dated record does not establish current inactivity or release shared resources.
Without a fresh exception, the corresponding twelve-hour point is 23:00:58.099 UTC,
conditional on fresh power/activity evidence showing no intervening operation.

## Recovery sequence required by production code

| Release | Source | Bundle | Exact owning versions |
| --- | --- | --- | --- |
| A, historical V1 | `a72fb5ba40162e6bdba34276846125b90d73c131` | `sha256:7c6b2602128242e68ab15f5e86e3017d5b1cf199090dcc5a5654e876cc612179` | auth1/problem1/submission1 |
| B, published V1 bridge | `0855e6bb8cf66af1484294952048c0170c427dc7` | `sha256:b79f0f041eb1a6d86015d546371cdd552c5c381e4a2ea63bfd9b040fecd3ad78` | auth1/problem2/submission1 |
| C, accepted canonical V2 | `55d867396df0a3d3a1d5d6f961d7ed1f860d9214` | `sha256:21ed38e2b8d33414d1edabed2b19f3bc169e4f69ead6fdcae486d436da1bdb6e` | auth1/problem2/submission1 |

`Journal.submit` requires `old.request.release == requested digest` during recovery.
`recovery_request.py` derives the request from the fresh operation-bound probe and
uses its retained release/source as candidate and fallback. While the retained
operation is B, **recover B**, naming that exact failed operation; observed 1/1/1
histories do not permit substituting A. The older recover-A instructions describe
an earlier operation and are superseded for the current B failure.

1. After separately authorized startup, require new App boot, fresh same-epoch
   observations and actual current operation/owner/system/catalog/fence/Job/Pod/CRI
   evidence. Capture protected stop-confirmation inputs and inner refusal before
   cleanup. Do not infer a database defect from a generic RecoveryRequired.
2. If current authoritative state still names failed B, construct and parse a
   fresh recover-B request with exact B source/digest/fallback and observed histories.
   Old Job termination and writer-fencing proofs remain mandatory. No journal edits.
3. At observed 1/1/1, successful reconciliation stays forward-required because B's
   target is 1/2/1. Require complete durable B-bound sealed proof and unchanged epochs;
   only then admit a separate deploy-B/B request. At actual target 1/2/1, recovery may
   verify B through the existing normal path; no additional deployment is fabricated.
4. Deploy unchanged C with B fallback only after B is actually verified at 1/2/1.
   At most three protected operations are expected: recover B, conditional forward B,
   then C. Verification is part of those operations, not a fourth invented dispatch.
5. Any changed retained operation, fourth owner, unexpected history/catalog/epoch,
   missing termination proof or uncertain guest command stops the prepared sequence.
   Preserve state; obtain the applicable current decision rather than guessing.

## Remaining runtime and authority prerequisites

- Guest agents/dependencies, actual unit states and host window, reader capabilities,
  retained telemetry UUID/LUN/mount/reserve, expired scoped certificates, five old
  CSRs/private backups and current Job/CRI state need fresh authorized inspection.
  A Run Command client timeout does not prove its guest process terminated.
- Judge-group empty and Submission scale-to-zero were observed before failed stop
  confirmation. No matching observation payload was saved at the actual refusal.
  Stale observation/epoch mismatch remains a hypothesis, not a diagnosed cause.
- The December 10 cutoff was exceeded by about 38 minutes. Existing native 11:00
  schedules were not aligned to that cutoff. A standalone independently controlled
  emergency path must remain effective if normal cleanup fails; stale `start.py`
  and cleanup-dependent deallocation scripts cannot supply that guarantee.
- Browser egress probes disagree and do not establish the authenticated browser's
  actual source. Old source/destination/time bindings are stale. A fresh exact
  single-source App-only TCP443 plan requires current identities and explicit approval.
- The state backend uses default-deny networking. Any previous temporary state-source
  exception was removed; prior grants do not transfer. An authorized operator must
  seal a current schedule-only plan through the existing state authority. No firewall,
  credential, permission or account-context expansion is prepared or performed here.
- New guest helpers require focused source review before authorized use. Synthetic
  tests do not prove current signer permissions, guest behavior, TLS, termination,
  migration, browser, resource or authoritative application-drain acceptance.

## Coherent proposed window — requires a new exact binding

This relative plan replaces contradictory historical phase maxima. It preserves the
existing ceiling of 120 minutes from the **first VM startup request**, two pair-hours
and USD1; it is not a new operational grant. Bind a concrete future T0, UTC native
schedule, resource/principal IDs, source hashes and independent timer before startup.

| Latest offset | Phase and stop condition |
| --- | --- |
| T0 to +10m | One startup each; Guest Agent Ready and no unresolved management command. Abort preparation if this bounded prerequisite fails. |
| +10m to +25m | Fresh read-only probes and approved bounded identity/state maintenance. Preserve retained state and scoped RBAC. |
| +25m to +60m | Up to three separately admitted first-attempt protected requests: recover B, conditional forward B, C. Do not start a request that cannot fit its own deadline plus acceptance and shutdown reserves. |
| +60m to +75m | At least 900 actual seconds on verified canonical C: correlation/metrics, browser dashboards/Explore and ordinary resource/query observations. If C is not ready by +60m, stop new acceptance work. |
| +75m to +80m | Operator grant expires at +76m or earlier only after its actual observation period; prove denial through the available route and capture final evidence. Native cutoff +100m leaves the required 15-minute browser expiry margin. |
| +80m to +100m | At least 20 minutes for normal authoritative drain, scoped restoration and independent deallocation. Both native schedules target +100m. |
| +100m to +115m | Existing independent emergency-deallocation path has its full 15-minute bound if normal shutdown failed. Emergency stop does not establish clean drain. |
| +115m to +120m | Five-minute contingency and independent terminal readback; absolute owner cutoff is +120m. No extension/retry. |

Check the existing `guest_maintenance.py gate` before each phase, using the exact
owner cutoff and the **entire remaining later-phase reserve**, never merely enough
for the current command. At minimum 2,400 seconds remain reserved after new
acceptance work for cleanup/emergency/contingency. The helper now also rejects any
attempt to lower normal cleanup below 1,200 seconds. Bind and prove the independent
cutoff mechanism before the first start; neither this helper nor a printed timeline
starts a timer, authorizes execution or proves deallocation. If the budgets cannot
fit, stop without consuming a startup; do not silently extend the ceiling.

## Compatibility with Notification V3 and publication

The sandbox Dockerfile, monitoring component/plugin lock and all three legacy
migration directories are byte-identical between canonical C source55d86739 and
frozen Foundation49c51028. V3's reviewed readers preserve historical V1/V2 validation,
immutable receipts, one executor and monitoring/core independence. No Foundation
implementation/QA/CI is repeated by this static Git comparison.

Complete M0-14's existing three-owner A/B/C recovery and canonical acceptance before
any Notification fourth-owner bootstrap. Use the accepted installed format1 archive;
do not replace it with a freshly built format2 package or change executor authority
inside this recovery plan. A Foundation source merge alone does not bootstrap a DB.
After a genuine four-owner V3 target exists, legacy A/B/C three-owner deployment is
ineligible; V3 needs real separately reviewed four-owner candidate/fallback releases,
controlled bootstrap/catalog/TLS and separately approved reader/executor transition.
No historical receipt can be relabeled or used as a mixed-map fallback.

PR95 remains frozen pending the genuine cross-tool and eligible human/last-push
reviews managed by the Orchestrator. After those and normal checks pass, recheck
exact refs/tree/protections and advance normal protected merge. Current protected
main is `ec92d937f024acf8a7858a2a72ab4a3fcb72edbb`; its reusable CI/OpenSpec references
`3898bec94914f4ac3fb91e555cbb956081625b50` predate Notification V3. Immutable V3
publication therefore also requires the separately reviewed compatible main
publisher/CI/executor transition already required by the accepted V3 contract.
Do not invoke an old publisher against V3 source, invent a successful CI receipt,
change protected pins or manually publish an alternative artifact. Codex2 owns
combined release ordering and the actual operator decision for that transition.

## Acceptance and closeout

Only actual canonical C acceptance can close Task6.2: exact deployed release/schema,
centrally queried App/Judge records and a complete submission-to-persisted-verdict
chain; HTTP/RPC metrics; authenticated System Overview/Judging Overview/Explore with
filters and correlation; anonymous and expired-session denial; at least 900 seconds
of bounded CPU/RAM/disk/series/ingestion/query data with no OOM/eviction/core regression
and five-second query p95 for the recorded set; ordinary retained telemetry behavior;
authoritative normal application drain and independently observed deallocation.
Preserve missing/failed results. Do not repeat accepted native/benchmark/destructive
campaigns, add paid infrastructure, or claim sustained capacity.

Then obtain evidence review, complete Task6.2 and the official M0-14 archive through
its established workflow. Foundation still needs its own approved disabled staging
health/schema2/no-effects/shutdown proof, official archive and actual postmerge
publication before F-READY. M0-14 acceptance and peer source PASS do not substitute
for those independent Foundation lifecycle receipts.
