# ADR-0015 — Restricted moderator directory for Notification digests

| Field | Value |
|---|---|
| Status | Proposed |
| Date | 2026-12-06 |
| Owners | Auth capability owner; Notification capability owner |
| Requirement | F-21 moderator digest; M110-R03 |
| Review | Orchestrator supports direction; independent architecture and Auth owner review pending |

## Context

Accepted [ADR-0007](0007-service-boundaries-and-data-ownership.md) authorizes Notification's background Problem
count and eligible-email queries, but does not establish a moderator directory. A daily durable per-recipient
digest needs an authoritative recipient set. Inferring it from browser sessions, user events or another
service's tables would be incomplete or violate ownership. This new cross-owner purpose merits a supplemental
decision under workflow §10. It does not amend any Accepted ADR or core-journey dependency.

Number coordination: fetched origin refs and active committed work were inspected; highest identifier was
0014. No committed 0015 was found. This proposal reserves 0015 on PR #95; recheck before acceptance/merge.
No uncommitted work or another agent's worktree was inspected.

## Proposed decision

Add Auth-owned, background-only `ModeratorDirectoryService.ListDigestRecipients` for the authenticated
Notification identity over certificate-verified encrypted transport and per-method authorization. No public
gateway route, public identity extension, address, name or cross-service SQL. Auth returns only UUIDs of eligible
non-suspended Moderator/Admin accounts; current activation requirements and native snapshot semantics require
owning review. Normal request authorization still uses the accepted token-role policy, not this directory.

A stable request UUID/due instant creates or recovers one immutable paged recipient snapshot. Tokens bind to
snapshot/caller, pages are ordered/unique, incomplete pagination is not a complete recipient population. Auth
owns any snapshot schema/index/migration and bounded query/admission capacity. Unknown/expired snapshots fail
explicitly; Notification cannot silently substitute a changed population during partial daily recovery.

The Orchestrator approves digest product direction: due 09:00 Asia/Ho_Chi_Minh, same-day [09:00,09:15) recovery,
no new effect attempts at/after cutoff or historical backlog, zero no notice, frozen complete successful evidence,
daily recipient uniqueness and the existing ADR-0007 PostgreSQL advisory-lock obligation. Active eligible
non-suspended Moderator/Admin and Pending plus claimed-undecided definitions remain subject to Auth/Problem
owner confirmation. Support for this restricted directory direction does not constitute independent architecture
or Auth owner acceptance; this ADR remains Proposed. See the permanent
[program decisions](../notification/decisions.md) and [contracts](../contracts/notification/README.md).

## Alternatives

- Problem-owned fanout/recipient discovery: would move Notification responsibility and add an Auth dependency
  to Problem; not selected or approved.
- Notification role projection: needs authoritative role lifecycle/backfill/correction events not present in
  M1-06; incomplete identity events are not sufficient.
- Browser-only/lazy digest: misses offline moderators and does not establish the required scheduled recipient
  effect. Requires product change rather than silent substitution.

## Consequences and gates

This proposal permits no implementation by itself. Architecture acceptance, Auth native/security/schema review,
Problem count/recipient definitions and all applicable runtime readiness must pass before affected adapters activate. Foundation and
Inbox/Realtime/moderation-fact work can proceed without the directory server; deterministic ports/doubles do
not invent wire contracts. The approved email-recipient method remains in a separate proto/service contract so
this decision does not block its otherwise reviewed native integration.

Require tests for authorized/wrong-service access, eligible roles/suspension, immutable complete pagination,
lost-response recovery, expiry/cutoff, no PII and bounded load that preserves Auth capacity. Separate managed
security/capacity and normal implementation/staging gates remain. Do not mark this ADR Accepted without the
required independent/human review and explicit acceptance; no owner sign-off is supplied here.
