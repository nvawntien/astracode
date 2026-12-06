# M1-06 domain event contracts

**Gate 1 Draft · NON-BREAKING.** These are initial versions of additive domain events. Reconcile
the draft with the accepted ADR-0005 and record the review before finalizing.
The [design inventory](../../../../openspec/changes/add-notification-event-contract/design.md#event-inventory--non-breaking-new-domain-events-only)
describes producers, triggers, subjects and consumers.

- The [registry](registry.json) maps each full event type to its payload schema, producer, topic,
  source, subject field and correlation policy. The Kafka key is the subject. In particular, the
  Quiz event belongs to the Problem producer and uses `astracode.problem.events`.
- The [envelope schema](envelope.schema.json) validates the common CloudEvents attributes. A
  file named after an event type validates that version's `data` object.
- The [supported examples](examples.json) cover all twelve event types. Failed pre-check examples
  identify the author, content and review cycle for both problems and quizzes.
- Each fixture declares `context.origin` as `request`, `scheduled` or `unknown`. Known
  `originatingRequestId` in request context must match the wire `correlationid`, a canonical
  lowercase 8-4-4-4-12 UUID. Omit the wire field when request correlation is unavailable or unverified.
  The event ID and AttemptID cannot establish request correlation. See
  [ADR-0005](../../adr/0005-api-and-event-conventions.md#5-correlation-id). The fixture fields
  `name`, `context`, `topic` and `key` sit outside the wire `event`.
- The [correlation fixtures](checks/correlation-fixtures.json) cover canonical and malformed UUIDs,
  empty or omitted values, and a judged submission without verified request origin.
- The [identity fixtures](checks/identity-fixtures.json) verify stable identity, skipping unsupported
  versions before recording processing, and switching versions with replay and backlog. The synthetic
  v2 representations exist only in these fixtures.

## Run the contract checks

Run from the repository root with Node.js 22.12+ and npm:

```sh
npm --prefix docs/architecture/contracts/events/checks ci --ignore-scripts
npm --prefix docs/architecture/contracts/events/checks test
```

This isolated tool uses Node's test runner, Ajv `8.18.0` in Draft 2020-12 mode and
`ajv-formats 3.0.1` with UUID and RFC 3339 date-time validation enabled. Its lockfile pins
transitive dependencies. No root or website dependencies are needed.

| Check | Expected result |
|---|---|
| Consumer compatibility | Validate the envelope and required fields of known payloads. Accept new optional fields. Classify an unsupported version as skipped before interpreting its payload. |
| Producer contract | Enforce the registry's source, topic, subject/key and origin context. Reject undeclared envelope and payload fields, including email, free-text comments, tokens, source code and testcases. |
| Payload and format | Cover moderation outcomes and failed pre-checks for both content types, both reminder recipients, and entitlement grant/extension/revocation. Fail on missing or mistyped required fields, invalid UUIDs/dates, and invalid numeric IDs. |
| Wire value size | Measure `Buffer.byteLength(JSON.stringify(event), 'utf8')`. Compact JSON has no wrapper or trailing newline. Test consumer acceptance at 65,536 bytes and rejection at 65,537 using a synthetic optional field and ASCII/multi-byte Unicode. Producers still reject that undeclared field. |
| Identity and dispatch | Preserve identity across versions. Skip unsupported versions with an empty processing history. After switching, suppress repeated effects and apply pending facts once. |

The draft uses the **65,536-byte limit** in accepted ADR-0005.
The fixture runner checks synthetic contract records with numbers in JavaScript's safe integer
range. Integrations must preserve existing integer IDs without rounding.
The checks cover contract shape, origin metadata, routing and simulated consumer behavior. The
owning producer, relay and consumer changes verify durable effects during crash, restart, concurrent
delivery and version transitions.
