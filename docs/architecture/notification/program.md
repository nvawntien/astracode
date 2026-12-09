# M1-10 Notification program ledger

**Phase: scoped Apply and source preparation; actual lifecycle remains per-child receipts.** This is the permanent milestone index;
the machine-readable [ledger](ledger.json) records child IDs, owner roles, requirements, tasks and real receipt
slots. Current assignments are Member1 Realtime, Member2 accountable Inbox, Member3 Moderation/Digest and
Member4 A04 UI; no GitHub identity is inferred. Historical supported packet: PR #95
`edc70e54f0e6c4cb2a7bacbae87f5c7de6bc331a`; develop baseline remains
`0855e6bb8cf66af1484294952048c0170c427dc7`. That proposal SHA is NOT an executable F-READY baseline.

The Orchestrator directs seven single-owner functional changes plus a separate SMTP refactor, independent
develop-targeting PRs, early human A/B/C work, and central Foundation/delivery/authorization/integration.
No integration branch or workflow-size exception is assumed. Each change now has its own actual proposal,
design, tasks and progress, and exclusive behavioral delta or explicit structural `skip_specs`.

## Child-change map

| Key / change ID | Accountable role | Prerequisites | Exclusive delta | Tasks |
|---|---|---|---|---|
| foundation / add-notifications-core | Central Foundation | Own Gate 1 | Structural only, skip_specs | F01–F09 |
| inbox / add-notification-inbox | A: Inbox/UI | F-READY | NC-02 | A01–A06 |
| moderation / add-moderation-notifications | B: Moderation/Digest | F-READY; affected contracts only | NC-03/04 | B01–B07 |
| realtime / add-notification-realtime | C: Realtime | F-READY | NTF-RT01/02/03 | C01–C06 |
| email / add-notification-email-delivery | Central delivery | F-READY, SMTP prerequisite; Auth email native review | NC-05/07 | D01–D06 |
| reminder / add-contest-reminder-client | Central authorization | F-READY; Contest native review for wire adapter | NC-08 | E01–E06 |
| integration / integrate-notifications-core | Central integration | Reviewed feature merges; approved GOV-01 timing if archives pending | NC-01/06/09 | I01–I07 |
| smtp / extract-shared-smtp-transport | Central Auth/shared transport | Own Gate 1; Auth regression boundary | Structural refactor, skip_specs | S01–S05 |

**Foundation F01–F09 source acceptance is9/9; independent technical Gate2 accepted at f437e1b6. Formal protected review/merge and staging/archive/F-READY remain pending. Member progress remains authoritative in child PRs.** Twelve requirement identifiers and T01–T14 program-card identifiers remain
stable. Proposals are under `openspec/changes/<change-id>`; after official archive their dated locations are
resolved by change ID, not hardcoded active-directory links. The planning checker supports either location.
There is no copied behavioral requirement in two child deltas. Canonical specs/Accepted ADRs/events are untouched.

## Current dependency inventory

Audit uses committed PR heads, never another owner's uncommitted worktree. Categories: **A** contract/interface,
**B** shared implementation, **C** external implementation, **D** persistence/migration, **E** fixture,
**F** runtime verification, **G** authorization/lifecycle. SOURCE IMPLEMENTED, LOCAL VERIFIED,
DEPENDENCY BLOCKED, INTEGRATION VERIFIED and LIFECYCLE COMPLETE are informational dimensions only;
they change no validator, checkbox or official state. A generated interface is not a server; a lifecycle-only
blocker does not revoke existing bounded DEV-READY/standing local source authority.

| Child / inspected PR head | Recorded tasks | Source/verification and next boundary |
|---|---|---|
| Foundation95/c2b0e074 | 9/9 source accepted | schema2/core/harness and historical SQL/image accepted; V3 runtime conflicts/formal merge/staging/archive/F-READY pending; no current merge CI |
| Inbox99/89d202af | 3/6 | A01–A03 accepted; SQL2groups/16subtests accepted; A04 owner handoff and A05/A06 joint criteria remain; no unrelated accepted backend rerun |
| Moderation100/d624e577 | 1/7 | B01 accepted; B02–B05 substantial source/doubles; SQL3groups atc56bba1f and Kafka at38b24dfb PASS; promoted digest SQL/source servers/integrated Kafka-to-SQL remain |
| Realtime101/97b1ae91 | 4/6 | C04/C05 actual SQL PASS; accepted C06 wrapper adopted at7d0031c0 and owning tagged compile verified; measurement remains gated, no missing wrapper |
| SMTP102/3a6e8aed | 5/5 source accepted | actual technical/Auth acceptance and22checks/3skips; Foundation/formal review/merge/staging/archive still required |
| Email108/638d746e | 0/6 | technical proposal PASS, runtime absent; Auth-email approval plus Foundation/SMTP Archived/own Apply gates |
| Reminder110/30a47883 | 0/6 | technical proposal PASS, runtime absent; native owner/security/Apply gates; client-first work must not require deployed Contest |
| Integration112/827e98e1 | 0/7 | bounded I02 directory/I03 Core SOURCE IMPLEMENTED; hosted verification21checks/3skips; candidate SQL/private security/capacity/assembly/lifecycle pending |

| Type / consuming tasks | Missing component and accountable owner | Contract/source/verification distinction | Smallest action; independent work still allowed |
|---|---|---|---|
| D/F/G — B02/B03/B05, B06/B07 | Shared coordination promotion; Codex4 | accepted precision/helper14e5a70d and agreed bridge; olderac49 SQL accepted, corrected5groups not run | Pinned verification after actual release/preflight, then separate promotion authority. Unapplied export below prepares source now; Member3 keeps mapping/doubles |
| E — same candidate run | Complete failure/timeout diagnostics in pinned14e5 supervisor; Codex4 | it still clips16384characters/loses timeout output; accepted47c4d154 Runner separately exists | Preserve14e5/grant unconsumed. Disclose limitation; any diagnostic supplement/new pin needs real authority, never silent substitution or repeated precision review |
| B/F/G — B04/B03/B05 | Auth directory server; Codex4/Auth owner | r2 approved/generated; dormant827e98e1/hosted tests PASS, no real candidate SQL/private TLS/capacity/live server | Focused source/schema review and separately authorized SQL before promotion/activation. Member3 clients/doubles proceed now |
| C/F — B04/B05 | Problem/Quiz count server/persistence; M1-07/M1-08 implementation assignee UNASSIGNED | counts-r2 approved/generated; no committed develop server or queue/remote conformance | Orchestrator assigns exact scope; handoff proto/problem/v1/review_digest.proto and a6f50dc. Member3 approved local client work continues |
| C/F — B02/B06/B07 | Moderation producers; M1-07/M1-08 implementation assignee UNASSIGNED; shared outbox separately Codex2/M1-13 | M1-06 events/cohorts accepted; outbox alone is not a finished Problem/Quiz producer | Owning producer uses accepted events in own transaction/outbox; separate broker/SQL passes do not prove end-to-end delivery |
| A/C/F — A04/A05/B07 | Historical moderation detail; Problem/M1-07 and Quiz implementation assignee UNASSIGNED | shared Problem REST candidate proposed, no approved/live owner endpoint | Assign/review owning contract/server. Notification never owns comments. Member4 mocks/safe unavailable state continue; actual detail/browser acceptance gated |
| B/F/G — A04/A05 | Shared credentials/Core; Codex4/Auth owner | accepted812d4b9d exists; interface not missing; asymmetric availability decision/browser acceptance pending | Member4 adopts Core independently; owner decision PR112 comment7540836480; no UI-owned generation or silent Auth availability change |
| E/F/G — C06 | Measurement; Member1 | wrapper47c4d154 accepted, owning compile verified, C04/C05 SQL preserved | No new wrapper work; F-READY/C05 acceptance/exact final grant. Preparation continues, no automatic rerun |
| E/F — A05/B06/B07/I04 | Joint browser/Kafka-to-SQL acceptance; owning test authors + central enrollment | separate real SQL/Kafka cases exist; joint tests not inferred | Owners supply actual joint source; Central registers real names/resource plan. No placeholder PASS, resource increase or member test takeover |
| B/F/G — D01/I02 | Auth email resolver; Auth owner/Codex4, security separately queued | exactc436abbb Auth business/source scope approved; dormant use-case/read-only source67bbdcc5 exists, ungenerated/no listener | Hosted/source review and separate Platform-security/pool/runtime acceptance; no D Apply or server readiness claim. D still requires SMTP Archived |
| A/C/G — E01/E02/E05/E06 | Contest server/producer; M2-01 implementation assignee UNASSIGNED; Notification client Codex4 | 5c1cf02c not owner-approved/generated; Foundation types/ADR0014 approved | Assign Contest owner/review exact contract; bounded local E02/E05 request only with explicit authority, no wire adapters |
| F/G — all final acceptance | Foundation F-READY/managed delivery; Codex4/Codex1/reviewers | source acceptance is not merge/stage/archive/publication; V3 technical PASS not Platform verdict | Queue Platform while M0-14 active. Preserve allowed local work; never relabel DEV-READY as F-READY |

### Coordination promotion source package

`python3 scripts/notification/prepare-coordination-promotion.py --output /tmp/<new-review-directory>` reads
immutable14e5 Git objects and checks every SQL/grant/helper/base hash, including frozen00001/00002. It writes
only an UNAPPLIED patch, eight exported central files and manifest outside every registered worktree. It
prepares schema3 startup/strict grants, denies recovery INSERT/position-guard DML, preserves native timestamp
helpers and includes a future promoted-role SQL test. No active migration/version/member source changes.
The schema3 catalog fingerprint remains null; exact deferred Platform owner/prefix/image/coordinator/smoke
work is listed. Review/rebase against the future Foundation source; never overwrite another owner or apply
this artifact under the candidate verification grant. Offline negative checks exercise hash/source drift,
ACL leakage, missing submicro grants and output isolation. SQL/promotion/catalog/image authority stays separate.

Member3's stable bridge: PrepareRequest/ReserveCall before RPC; FreezeEvidence receives exact native ObservedAt;
LoadEvidence after takeover reconstructs full precision; CommitRecipient owns daily uniqueness/inbox/version
and returns TargetID/Exists/ObservedAt, never fabricated CommittedAt. Member3 owns its mapping and typed
DigestInboxWriter SQL callback, not a competing persistence protocol; no network inside that transaction.
Native handoffa6f50dc remains unchanged; no whole candidate branch or unrelated ledger import.

## Foundation Ready

**Actual F-READY commit: UNPUBLISHED (`null` in ledger). Do not branch implementation from the proposal head.**

F01 registers the new Go module in quick/full scripts and CI immediately. F02/F07 supply reviewed Goose schema,
version-before-start checks, real owning-DB harness, fixture guards and test-db registration. F03/F04 provide
one Actor/visibility/session policy and one transactional effect/disposition/partition frontier. F05 provides
pinned approved native generation and stable typed ports. F06 creates executable A/B/C probes and deterministic
Auth/Problem/Contest/mail/clock doubles. F08 wires all effects off and CI contract/codegen coverage. F09 records
the exact candidate and real evidence. These are Foundation, not final-integration tasks.

Measurable exit criteria:

1. Go 1.25.8 quick/full and hosted CI include Notification explicitly, with meaningful tests; no unregistered
   module or empty test coverage claim.
2. `make test-notification-unit SLICE=inbox`, `SLICE=moderation`, and `SLICE=realtime` each compile/run actual
   `internal/contracttest/<slice>` probes from the merged Foundation, with no remote server or Azure requirement.
3. `make test-notification-db SLICE=<slice>` and the owning migration fixture exist, reject unapproved resource
   use, and pass authorized Foundation SQL/constraint/role/atomicity cases with cleanup evidence. A skip is not proof.
4. Shared exact-identity/raw-byte/contiguous-offset tests, actor/session tests and deterministic protocol doubles
   pass. List/count/read/SSE reference one predicate; unavailable revocation evidence fails closed.
5. Pinned generator/regeneration checks and approved contract manifest exist. Necessary approved client generation
   occurs in F05 or B04/D01/E01 before the adapter; I01 never creates its first generated client. Unapproved
   external sets are not generated/imported. Inbox/Realtime and moderation-fact probes need no digest server.
6. Every default business flag/worker is disabled; startup schema/ingress/config validation and bounded shutdown
   work. No public feature or deployment is activated merely to publish F-READY.
7. Foundation's genuine Gate 2/merge, approved staging health/schema/no-effects evidence, authorized official
   archive and postmerge CI receipts are recorded. The central owner then publishes an exact develop-ancestor
   `ready_commit` plus merge/archive SHAs and immutable contract/tool hashes. No receipt is invented here.

Baseline tooling initially cannot use unapproved external wire contracts. Self-owned ports/doubles are complete
enough for independent A/B/C tests. Auth email, directory/Problem counts and Contest native generation are
separate approval sets. Missing one blocks its adapter, not Foundation's module/CI/policy/harness progress.

## Dependency DAG

```mermaid
flowchart TD
 F[Foundation F01–F09] --> A[Inbox A01–A06]
 F --> B[Moderation/Digest B01–B07]
 F --> C[Realtime C01–C06]
 F --> D[Central email D01–D06]
 F --> E[Central reminder E01–E06]
 S[SMTP S01–S05] --> D
 A --> I[Integration I01–I07]
 B --> I
 C --> I
 D --> I
 E --> I
```

Within each child, tasks are ordered as listed; test doubles permit parallel development across children.
B01/B02/B03 do not require B04's actual servers. B04/D01/E01 are contract-reviewed generation gates, not
remote runtime readiness. Remote durable tests follow with their owners. Initial human waves are A/B/C only;
delivery/authorization/controller work remains central. [Onboarding](onboarding.md) gives commands and file bounds.

## Task accounting

The JSON ledger maps every leaf to stable T01–T14 cards. T12's initial module/CI/migration/generation work moved
to F01/F05/F07/F08; integration retains only assembly, public route/shell registration, reviewed Auth servers
and joint acceptance. T01/T02/T03 are now F01–F09. No previously completed implementation is lost: old packet
had 0/14; current Foundation source acceptance is9/9. This Foundation branch leaves all43 non-Foundation checkboxes unchanged; actual member progress is recorded in each member PR. Only the accountable child owner updates its tasks/progress; program owner
updates this ledger after exact evidence. Feature contributors do not edit other children's accounting.

## Lifecycle and governance

Each child needs its own independent Gate 1 exact-head approval before Apply, later cross-tool/human Gate 2,
technical CI before normal protected develop merge, actual approved staging acceptance, separately authorized
official OpenSpec archive, canonical/contract verification and final develop CI. Merge, archive and managed
activation are distinct states. No administrator bypass is authorized by this M1-10 proposal.

Foundation has structural skip_specs, but is an implementation/enabler change, NOT ADR-only: it retains normal
staging and archive requirements. SMTP refactor similarly requires Auth regression and controlled staging
verification before archive. Prior M1-06-CONTRACT-STAGING-SUBSTITUTION is change-specific and does not apply.

**GOV-01 — Approved narrowly scoped M1-10 dependency/staging policy:** allow feature
code merges behind disabled flags and central integration after their reviewed merges while their archives
await the common staged assembly. One approved immutable staged release can provide separately mapped evidence
for multiple child scenarios; then archive children in dependency order and verify each canonical delta/receipt.
This changes dependency timing, NOT the obligation to stage/archive or obtain resource/deployment approval.
Do not treat an unarchived dependency as lifecycle complete; the approved timing permits assembly only with the recorded review/CI/disabled-feature boundaries. No unrelated staging exemption is created. Foundation uses its normal independent lifecycle.

The canonical delivery plan is not edited. This ledger proposes refining M1-10's one row into these work
packages and interpreting M1-10→M2-01 as contract/client checkpoint first, server/joint readiness later. The explicit Orchestrator decision records these semantics; no canonical plan edge is removed.

Code/mock conformance can complete without an external server. Actual moderation details/counts/quiz producers,
Auth directory/security, M1-13 publication and Contest serialized authorization remain named live activation
gates. Managed email additionally needs all Accepted ADR-0009/0014 security, quota, reserved Auth capacity,
physical-fence/deadline and owner evidence. Managed serving stays single replica under ADR-0007 §5.5 until its
separate multi-replica gate is approved; local two-replica tests are evidence only, not deployment permission.

## Evidence and status

Independent focused review at `5d60b1f851f82958e49eba6fa1215951950cf720` supports M110-R01–R06 at the design/planning level. R07 is addressed for final Foundation-only review; R08 is withdrawn. ADR-0015 is Accepted and exact directory/counts-r2 owner decisions are recorded; other owner/readiness gates remain pending; digest direction, realtime/client sequencing and narrow GOV-01 are now approved. Foundation Gate 1/Apply are explicitly approved; independent technical Foundation Gate2 is accepted atf437e1b6; formal GitHub review/last-push approval and normal lifecycle remain pending. Current actual
verification and exact pushed head are recorded in PR #95 and [refinement disposition](review-refinement.md).
This Foundation PR records only authorized Foundation Apply/local verification; actual bounded member Apply remains separately recorded on child PRs. No deployment or managed email.


## Foundation Apply checkpoint

The Orchestrator records independent Foundation-only Gate 1 PASS and authorizes F01–F09 at
`a354bac37ce7df7d97c6add5e12407d38d73b90a`. No other child's Apply is approved. Task status is derived from
its task checkbox and its exclusive `children/<change-id>.json` record. The central ledger owns only shared
scope and gate/lifecycle receipts; child owners submit task evidence without a shared-ledger edit. Commit the
two child-owned paths together; permanent CI rejects partial or foreign updates. See the validation README.

Foundation source acceptance is complete, but F-READY remains unpublished and formal protected Gate2,
merge, staging, archive and post-merge verification are still pending. See [Foundation implementation](../../../services/notification/README.md).

## Focused Gate 2 corrections

Review83bea89 requests focused corrections; historical implementation/SQL receipts are preserved. F02/F04/F07
were reaccepted against the new measured SQL receipt. The bounded R10 extension is source-accepted, including F08/F09 and ADMIN OPTION SQL checks.
See [current correction evidence](evidence/add-notifications-core/focused-corrections.md). Managed run3 passed13/13 in25.676989s;
the migration-image four-owner prefix build/inspection passed in95s, each with independent cleanup. Actual
protected executor transition and managed staging remain separate gates. Frozen schema2, REST revision,
native-owner gates and member ownership remain unchanged.

## Approved limited DEV-READY

The [provisional manifest](dev-ready.json) and [onboarding](onboarding.md#approved-limited-dev-ready-fallback)
pin an independently reviewable local candidate at b058120. The Orchestrator approved limited local use; it is **not F-READY or lifecycle completion**.
It does not alter F-READY, task accounting or Gate1. The validator permits only explicitly bound A/B/C local
implementation after each child Gate1/Apply and rejects provisional merge/staging/archive. Feature merge/staging/archive/activation stay blocked
until actual Foundation dependencies. R10 implementation continues independently.

## Assignment and implementation references

Member assignments are tracked in GitHub Issues [96 — Inbox/UI](https://github.com/nvawntien/astracode/issues/96),
[97 — Moderation/Digest](https://github.com/nvawntien/astracode/issues/97), and
[98 — Realtime](https://github.com/nvawntien/astracode/issues/98), under tracking Issue94. This architecture
index does not assign members or approve work. Each existing child design.md owns technical guidance,
tasks.md owns task definitions/verification, and progress.md owns current blockers/evidence. Gate1 is the
actual child draft PR under the repository workflow, not a copied review packet. Personal agent prompts are
supplied in conversation. Existing approved DEV-READY scope and normal later lifecycle gates are unchanged.
