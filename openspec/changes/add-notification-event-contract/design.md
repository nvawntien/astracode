## Context

See [proposal.md](proposal.md). The current Kafka traffic for official judging uses commands and results in
[pkg/judge](../../../pkg/judge/). Submission applies a result only for its current attempt before downstream
domain facts should be visible. See [flows](../../../docs/codebase/FLOWS.md) and
[Submission's spec](../../specs/submission/spec.md). The separate event contracts are proposed in
[ADR-0005 §§3–5](../../../docs/architecture/adr/0005-api-and-event-conventions.md#3-domain-events) and the
[ADR-0007 dependency map](../../../docs/architecture/adr/0007-service-boundaries-and-data-ownership.md#3-dependency-map).
Both ADRs are still Proposed on develop. The draft follows the conventions available there, with the specific
interpretations below marked for Gate 1 reconciliation. NFR-R04 governs duplicate effects, NFR-S13 privacy and
NFR-O01 request correlation.

## Goals / Non-Goals

**Goals:** Give producers and consumers the same reviewable contract and synthetic cases for M1/M2 integration.

**Non-Goals:** Changing the judging pipeline or implementing event transport, runtime consumers or notification delivery.

## Decisions

### Envelope and message identity

Use CloudEvents structured JSON over Kafka. Machine-readable drafts use
[JSON Schema Draft 2020-12](https://json-schema.org/draft/2020-12/json-schema-validation). Store one schema for the
envelope and a separate schema for each full event type. Select the payload schema by the envelope type. Validate
the broker topic, key and encoded length separately. Using a schema per event lets one payload evolve without
requiring unrelated producers to release. A single service-wide union would couple their contract updates.

The actual wire value is the CloudEvents object. The fixture wrappers contain a topic and key because those values
are Kafka metadata. Retain `id» as the UUID of the fact across redelivery. An aggregate `subject» is a string.
Canonical decimal IDs go in `subject» and the UTF-8 Kafka key for existing numeric aggregates, while payload
`problem_id» and `submission_id» retain integer types. New entity IDs use UUIDs. Consumers must preserve numeric
identities when decoding legacy-sized integers. `time» is UTC with a trailing Z and is kept stable on replay.
Include `correlationid» for request-triggered events and omit it for scheduled events without a request.

The draft interprets the 64 KB cap as **65,536 UTF-8 bytes for the complete serialized value**. Producers emit only
declared fields, while older consumers allow unknown optional fields. Payload schemas alone cannot verify byte
size, source/type/topic relationships, privacy of arbitrary fields or delivery semantics. Apply those as separate
contract checks.

### Event inventory — NON-BREAKING, new domain events only

| Producer / later change | Type | Subject / key | Trigger and consumers |
|---|---|---|---|
| Problem · M1-07/M1-08 | `astracode.problem.content-submitted.v1» | Content item | Content enters review. Analytics. |
| Problem · M1-07/M1-08 | `astracode.problem.pre-check-completed.v1» | Content item | Automated pre-check finishes. Analytics. |
| Problem · M1-07/M1-08 | `astracode.problem.moderation-decided.v1» | Content item | Review decision commits. Notification and Analytics. |
| Problem · M1-08 | `astracode.quiz.answered.v1» | Quiz attempt | Answer outcome commits. Learning and Analytics. |
| Submission · M2-01 | `astracode.submission.judged.v1» | Submission | A terminal verdict commits for the current attempt. Contest, Learning and Analytics. |
| Contest · M2-01 | `astracode.contest.registered.v1» | Contest | Registration commits. Analytics. |
| Contest · M2-01 | `astracode.contest.starting-soon.v1» | Contest | Reminder recorded for one registered participant. Notification. |
| Contest · M2-03 | `astracode.contest.finished.v1» | Contest | Final standings and ratings are recorded. Analytics. |
| Learning · M2-04 | `astracode.learning.node-completed.v1» | Roadmap node | Node completion recorded for one user. Analytics. |
| Auth · producer scope to assign | `astracode.auth.user-registered.v1» | User | Account creation commits. Analytics. |
| Auth · producer scope to assign | `astracode.auth.user-verified.v1» | User | Account verification commits. Analytics. |
| Auth · M1-04 | `astracode.auth.entitlement-changed.v1» | User | Premium is granted, extended or revoked. Analytics and later Notification. |

Each producer uses `astracode.<service>.events», with `source» set to `astracode/<service>-service». For instance,
the Quiz type above uses the Problem producer's topic. Producer change IDs in the table indicate the intended
handoff, rather than approval to expand any change. Assign and review any unowned Auth publication in a separate
producer scope.

For moderation, use controlled categories and a decision identifier. Arbitrary moderator comments can contain
personal or premium content and are excluded from Kafka. M1-07/M1-10 must decide the authorized path for displaying
the full reason or comment required by F-21. The moderator digest remains a scheduled count lookup to Problem,
as described in ADR-0007. For a reminder, keep one event per recipient instead of one unbounded recipient array.
M2-01 owns scheduling, including reschedule and late-registration rules.

A judged event carries the current attempt identity, original submission time and terminal verdict after the
accepted state transition. It carries no source, diagnostics or testcases and never substitutes for the judge
result message. Contest uses original submission time for ranking. M2-01 and M2-03 review how rejudging affects
final standings; the event contract supplies attempt and time provenance. `contest.finished» means finalized
standings and ratings, so the window closing alone does not trigger this event.

### Evolution and production ownership

New optional fields and new event types are additive. A breaking payload change needs a new version. Consumers
dispatch supported versions before deduplication and keep the event identity when two representations of one
fact coexist. The producers and consumers own replay and durable idempotency tests under their changes, and M1-13
owns relay guarantees. Use the existing outbox and accepted current-attempt result as sources of truth, and
preserve the existing judge message format.

## Risks / Trade-offs

- Proposed conventions may change at review → reconcile envelope options, sizes and versioning with the accepted
  ADR-0005 and ownership with ADR-0007 before finalizing.
- A shared delivery ID alone cannot guarantee an external effect runs once → verify idempotency at the producer
  and each consumer, including the channel-specific delivery behavior in M1-10.
- Optional-field compatibility is independent from producer privacy → verify published allowlisted fields and use
  synthetic data in examples and logs.

## Migration Plan

Review and merge the approved contract before dependent consumers. This contract change has no runtime rollout.
If a later change publishes a new version, publish both versions as specified by ADR-0005, and remove the old
version only after consumers move. Runtime deployment and rollback remain part of the producer and consumer changes.

**Doc impact:** Finalize the contract index in
[docs/architecture/contracts/README.md](../../../docs/architecture/contracts/README.md).
The [draft catalog](../../../docs/architecture/contracts/events/README.md) describes schemas and fixtures. The
planned architecture file `docs/architecture/integration-events.md» is absent. Record that in review and leave
the broader integration document for its own authorized work.
