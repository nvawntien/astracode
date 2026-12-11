## Context

ADR-0007 places Community, Quiz and moderation in Problem Service. Reuse PR11479fe83b9 `reviewlifecycle`, `ReviewUnitOfWork` and `ReviewPublications`; consume confirmed PR125d57c90bc TrackAccess. This branch starts at develop9b3c1f7c and selectively adopts only these business dependencies. Issue127 owns coordination with Codex8; issue124 owns TrackAccess adoption.

## Goals / Non-Goals

Implement useful independent Community application behavior now: eligibility policy, staff claim and decision orchestration. Complete admission/precheck/approval publication and UI remain the feature goal, with real prerequisites kept explicit. No competing transaction, Outbox, authority service, review framework or migration implementation.

## Decisions

New files under `services/problem/internal/application/usecase/community` own application orchestration. Canonical review lookup supplies author, exact frozen binding, public subject and track; request input cannot choose the author or mutate the submitted revision. Trusted middleware must supply actors; internal application types are not a public authentication path.

Require supported authenticated staff, full TrackAccess, undeleted canonical content and current DSA containment before a claim/decision. The existing owning transaction independently rechecks author/current cycle/frozen inputs/claim ownership. Logical commands hash complete typed inputs including private decision text; replay cannot change its binding. Execute mutations and the existing typed publication port in the same owning work callback. Use database decision time, not a local invented event time. Failure returns through the existing transaction and causes rollback. Preserve commit uncertainty for same-command primary recovery.

Eligibility policy consumes already verified, exact-bound owner evidence and retained cross-kind reservations. Missing, future or expired evidence is unavailable; definitive ineligibility is denied. It cannot supply Auth/Submission freshness policy or trusted Problem precheck execution. New authority adapters stay unregistered until D01/D02/D04/D06 are supplied by owners. The existing transaction refuses approval until its canonical publication/dataset cutover is ready; the application must preserve that result.

## Risks / Trade-offs

Application tests prove composition and policy, not actual SQL or trusted remote authority. Codex8 retains existing persistence/producer files and active Problem source ownership. Codex4 retains shared policy/Auth entitlement propagation; Codex1 owns migration allocation and shared contracts. No silent acceptance inferred from pending Issue responses.

## Migration Plan

No schema change in this increment. Existing unpromoted Problem candidates remain with Codex8/Codex1. No owning table or expected-version edits. Current public publication behavior remains until the coordinated reviewed cutover.

## Open Questions

Actual eligibility/precheck source handoffs, admission creation, approval/publication cutover and public routes/UI remain tracked in Issue127. Doc impact is this change's artifacts and Issue handoff; no architecture rewrite required.
