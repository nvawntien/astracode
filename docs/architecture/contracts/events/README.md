# M1-06 domain event contracts

**Gate 1 draft · NON-BREAKING**. These are initial versions of additive domain events. The
[design inventory](../../../../openspec/changes/add-notification-event-contract/design.md#event-inventory--non-breaking-new-domain-events-only)
lists the producer, trigger, subject and consumers for each type. Reconcile with the accepted ADR-0005
before finalizing.

- [Envelope](envelope.schema.json) validates the common CloudEvents object.
- A JSON file named after the full event type describes that type's `data` object.
- [Examples](examples.json) contain 12 event types and a second reminder recipient for one contest.
  Each record wraps the wire `event` with Kafka `topic` and `key` metadata.

Use Draft 2020-12 with format assertions. Check topic, key and encoded bytes separately.
Producers emit declared fields, while consumers tolerate new optional fields. Runtime delivery
and idempotency evidence belongs to the later implementation changes.
