# Gate 1 decision and coordination log

All items below are **Proposed** unless explicitly described as an existing Accepted ADR policy. This packet
does not approve itself, change the delivery plan, assign named members or waive runtime readiness.

| ID | Recommendation and alternatives | Approval / scope |
|---|---|---|
| D10-01 execution decomposition | Seven single-owner functional changes, foundation first, feature PRs to develop, final integration last. Single integration branch is the alternative but requires explicit workflow size/topology exception | Orchestrator confirms this recommendation in this session; execution topology still awaits Gate 1. SMTP extraction is a separate small refactor prerequisite under workflow §4, not silently bundled into feature work. See contributors.md |
| D10-02 digest recovery window | Recommend 09:00 inclusive to 09:15 exclusive, same local day, no historical daily catch-up; alternatively skip missed run until next day. Freeze first successful nonzero snapshot and recipient population for retries | Orchestrator explicitly allowed **proposing** 09:15 for review, not product acceptance. Confirm queue definition, Moderator/Admin recipient roles and snapshot/restart semantics with Problem/Auth at Gate 1 |
| D10-03 private contracts | Auth email lookup + moderator-ID directory, Problem count snapshot and Contest authorization fields as drafted. Auth/Problem/Contest owners review their server contracts; M1-10 owns Notification clients and Auth integration scope | Accepted ADR-0007 already authorizes count/email lookups; ADR-0014 authorizes Contest protocol. Moderator directory is a new restricted background query requiring explicit owning approval. No new core-journey or moderation-detail dependency |
| D10-04 realtime mechanism | Durable per-user version with bounded DB polling and latest-only SSE invalidation. Alternative Redis wakeup may optimize later but is not correctness authority | Gate 1 architecture review plus C04/P05 measurement at Apply; no change to existing Submission SSE |
| D10-05 milestone dependency interpretation | Publish M1-10 contract/F-READY client checkpoint so M2-01 starts server/scheduler work; joint live acceptance follows, managed execution remains off meanwhile | Orchestrator confirms sequencing at Gate 1; do not require full M2-01 runtime before M2-01 may begin, or claim mock evidence is real integration |
| D10-06 physical/commit deadlines | Candidate bounded subprocess controller and exclusive in-app transaction barrier; preserve 30s/2s/5s/three-call Accepted ADR bounds. No relaxed deadline or DB-fence-only substitute | M1-10/M2-01 must prove stale-worker, clock, cleanup and durable commit cutoff behavior before execution. If feasibility proof fails, keep channel flags off and escalate; no new architecture accepted in this packet |
| D10-07 rollout/retention | No automatic effect-history purge, managed email off, digest/contest separately gated pending owners; feature flags externalized with startup validation | Readiness/retention owners approve policy/capacity before activation/deletion. No vendor, quota allocation, cloud resource or deployment selected |

## Existing accepted decisions retained

D01: Contest serializes immutable per-attempt grants with schedule/registration; an authorized old revision may
complete only within its original bound. D02: normal/catch-up share logical uniqueness and exclusive start cutoff.
D03: shared generic SMTP, separate policies/credentials; no auto-resend after indeterminate acceptance, even if
that misses a reminder; in-app is independent. D04: authenticated frontend → Problem for authorized historical
moderation details, never Notification → Problem detail RPC. D05: Auth account publication is a separate owning
follow-up requiring reviewed M1-13. D06: KPI completeness remains M3-04. These are not reopened.

## Review gates

Gate 1 reviews this whole design/contract/member packet; it is not runtime authorization. The single large
program must be repartitioned into the approved single-owner changes before Apply, or obtain an explicit
alternative workflow exception. No such exception or Apply is currently authorized. Child proposals reuse this
packet and split requirement ownership without overlapping canonical deltas; each follows normal gates.

Mandatory owner-review evidence is not supplied: Auth private recipient/directory and SMTP regression boundary;
Problem count snapshot and moderation-detail endpoint; Contest native protocol; platform listener identities,
gateway/egress/secrets/capacity; frontend shell ownership. Missing owner agreement blocks the affected contract
freeze/activation, while unaffected read-only design and fixture work can proceed after their own authorization.
