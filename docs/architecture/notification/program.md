# M1-10 Notification program ledger

**Phase: Foundation-only Apply; Gate 1 approved. Other children remain Propose.** This is the permanent milestone index;
the machine-readable [ledger](ledger.json) records child IDs, owner roles, requirements, tasks and real receipt
slots. No actual member is assigned. Historical supported packet: PR #95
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
