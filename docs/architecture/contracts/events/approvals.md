# Orchestrator approvals and review boundaries

Source: explicit Orchestrator instructions in this session, dated 2026-12-06, following supplied independent
Round 3 PASS at M1-06 `a7743a5890d01892a3545b0502ff5743448e1ff8` and M1-11
`46297e3d612da09ef9c940496803cfd1230f85de`. Those hosted heads had 19 successful checks and three intentional
skips each. This records supplied human decisions; it does not fabricate a GitHub review or another owner's
sign-off. The agent has not independently approved its own work.

| Decision | Approved policy / ownership | Remaining gate |
|---|---|---|
| D01 | Restricted background Notification → Contest authorization; durable linearization against schedule changes; immutable reminder/revision/recipient/channel/attempt/expiry binding; legitimate old-schedule attempt may complete within its original bound | Detailed ADR-0014 protocol independent review, then M2-01/M1-10 native contract and runtime acceptance; no bare lookup/cache/token-only implementation |
| D02 | Normal 30-minute reminders plus eligible late-registration/new-revision catch-up before applicable start; same logical uniqueness/kind; no new obsolete authorization or deadline extension | M2-01 scheduling and M1-10 delivery acceptance; existing authorized attempt governed by D01 |
| D03 | Shared generic SMTP transport; independent Auth/Notification adapters/policies/templates/credentials; no automatic indeterminate resend; durable transient non-acceptance required for retry; missed reminder accepted to avoid duplicate application attempts | ADR-0009 accepted by explicit Orchestrator governance; owner implementation/security/quota/capacity/readiness reviews remain mandatory; managed email disabled |
| D04 | Problem-owned authenticated moderation detail API; Notification stores IDs/categories; frontend reads Problem; ownership/staff/history/visibility/fail-closed checks; no Notification detail RPC | M1-07/M1-10 endpoint/native contract and runtime acceptance |
| D05 | Auth owns registration/verification publication, using reviewed M1-13 shared outbox | Separately authorize proposed Auth work item and plan integration in [handoffs](handoffs.md); no Auth producer implementation here |
| D06 | M3-04 owns unresolved KPI sources, denominators, cohorts, history, calendars and classification | Close all [audit](analytics.md) limitations before complete KPI coverage; no Analytics implementation/dependency invented here |

## Gate 1 and contract-only Apply

The existing exact contract checkpoints passed independent technical review. Product choices D01–D06 are now
approved. The newly authored supplemental protocol remains Proposed and the finalized exact-head artifact
checkpoint still requires independent review before crossing applicable gates, as explicitly required by the
Orchestrator and repository workflow §4/§5. Neither passing tests nor these recorded approvals self-certifies
that new review. M1-06's 14 contract tasks remain accurately unchecked until formal Gate 1 completion is
recorded; their evidence is prepared without depending on later services' runtime completion.

Contract-only Apply is authorized after that gate; production runtime Apply is not. The remaining review is
of the new checkpoint/protocol, not a reopening of previously passed technical findings or approved policy.
ADR-0009 architecture acceptance is independent of ADR-0014 protocol acceptance. No owner readiness reviews
are fabricated, no accepted ADR-0007 is rewritten, and no merge/archive/deployment is authorized.

The Orchestrator explicitly clarified the gate in this session: “Finalized exact-head review must precede
M1-06 contract-only Apply; leave task boxes unchecked.” Therefore all 14 tasks remain unchecked at this
finalization checkpoint despite prepared passing evidence. This is an explicit gate, not a runtime dependency.
