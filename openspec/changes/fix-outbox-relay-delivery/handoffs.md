# Member handoffs and delivery-plan review

## Codex 3 — active M1-03 owner

Accepted ADR-0007 §4.1 is now on develop through PR #86, merge a395294. Provided handoff: before M1-04 entitlement
readiness, Beyond LeetCode reads/submissions fail closed; a teaser uses only an explicitly safe metadata projection.
Preserve existing DSA behavior and independent staff authorization/visibility. M1-03 remains DSA + Beyond LeetCode
track work, not premium implementation. Identify affected paths/access-matrix cases and any rule-6/M1-04 sequencing
blocker for the Orchestrator; do not allow a permissive transition. Owner confirmation remains pending; this file
provides the accepted handoff without claiming an external message, member approval or worktree change.

## M0-14 owner (PR #84)

The exact pinned overlap matrix is in integration.md. Preserve correlation implementation, Ready contract, logger,
private registry and diagnostic compatibility. Review the adapter extraction and legacy observer projection after
PR #84 merges. Supply no native fixture credentials/resources. M1-13 uses separate tests and must not recertify
M0-14's live environment. Changes in PR head require a refreshed matrix before integration.

## M1-06 member

Accepted ADR-0005 defines envelope, source+id identity with global event UUID invariant, subject/key, 64KiB domain
limit and same-fact dual-version publication. M1-13 supplies publication identities, transaction/claim/order contract
and opaque byte delivery; M1-06 supplies real envelope/data schemas, version/lane/key expectations and synthetic
contract examples under its own change. Reconcile canonical correlation and combined contest.finished semantics
with accepted ADRs. No schema or member-branch edits here. Real producer integration waits for approved schemas;
shared relay code does not wait for running domain producers.

## Proposed delivery-plan corrections — Orchestrator review only

| Edge / gate | Kind | Justification / limits |
|---|---|---|
| M0-10 → M1-13 | Architectural decision | Relay identity, dual publication and ordering use accepted ADR-0005; currently only M0-12 listed |
| M0-12 → M1-13 | Architectural decision | Already listed; fulfilled by accepted ADR-0007, not proof relay implementation exists |
| M0-14 → M1-13 integration tasks | Implementation integration | New explicit seam gate, not a blocker to isolated shared-core planning/implementation after Gate 1 |
| M1-02 / owning migration policy → M1-13 | Runtime cutover | Submission migration/version 2 and preserved old rows; no new framework or automatic DDL |
| M1-06 ↔ M1-13 | Contract coordination, not circular runtime dependency | Envelope/key/lane/publication expectations reviewed jointly; schemas and relay can be engineered in parallel |
| M1-13 → M1-04 event-producing portion | Runtime producer | Auth entitlement events need shared outbox before emission; M1-04 also needs M1-06 contract gate |
| M1-13 → M1-07 | Runtime producer | Existing listed edge retained; same rule extends to M1-08/new producers |
| M0-12 / M1-11 → M1-10 | Decision / integration | Recipient lookup and email choices; M1-10 need not publish Kafka events merely to deliver notifications |
| M1-06 / M1-13 → M2-01 | Contract / runtime | Judged/Contest event producers require approved schemas/shared delivery before runtime acceptance |
| M1-04 → subsequent content paths incl. M2-01 where applicable | Architectural/runtime access gate | Accepted transition handoff and rule 6; no new premium requirement for DSA |
| M1-13 + M2-06 + M2-01 → M2-07 | Runtime acceptance | Existing load/fault integration dependencies; separate capacity resources, not consumed here |

The delivery plan remains untouched. M1-13 does not take over M1-06, complete M1-04, change M1-03 scope, or claim
M0-14 completion. M0-12 owner/data boundaries and M1-11 recipient/transport separation remain unchanged.

Review follow-up handoffs: M1-06 owner must approve real aggregate/type/version lane mappings and evolution barriers;
no schema ownership changes. M0-14 owner must review historical astra_outbox_exhausted threshold versus FAILED and
judging-overview dashboard/alert help, preserving metric identity/freshness. Infrastructure owner must separately
review any old-publisher exclusion/restart-prevention and alert loading; without evidence activation is blocked.
None of these handoffs authorizes member-file edits or managed operations.
