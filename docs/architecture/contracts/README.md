# Contracts

Machine-readable interfaces between AstraCode components. The rules are defined in
[ADR-0005](../adr/0005-api-and-event-conventions.md); this page indexes the files and summarises the rules.

## Index

| Interface | Location | Contents |
|---|---|---|
| Domain events | `events/` (created by M1-06) | One JSON Schema of `data` per event type and version (`<type>.json`). The first event types come with M1-06. |
| REST APIs | `openapi/` (created by the first change that documents an endpoint) | One OpenAPI 3.1 file per service (`<service>.yaml`), filled in as changes add or change endpoints. |
| gRPC | [`proto/`](../../../proto/) | Source of truth; generated Go in `pkg/pb/`. |
| Judge command messages (legacy) | [`pkg/judge/`](../../../pkg/judge/) | `JobMessage`, `ResultMessage`. They keep their format and accept only NON-BREAKING changes. |

## Rules in brief

- **HTTP JSON body** uses `{status, code, msg, data}`. Validation errors may add `errors: [{field, code, msg}]`.
  Non-JSON streams follow their own contracts. New business codes in `pkg/response/codes.go` use their first three
  digits as the HTTP status. Clients rely on the HTTP status first and handle empty gateway errors.
- **Data:** snake_case fields, RFC 3339 UTC timestamps, `lower_snake_case` enums, UUID strings for new entities,
  `page`/`limit`/`total`/`total_pages` pagination (cursor allowed for unbounded lists).
- **Events** use CloudEvents 1.0 structured JSON and versioned types `astracode.<domain>.<event-name>.v<N>`.
  The producer `astracode/<service>-service` writes to `astracode.<service>.events`. The Kafka key is the UTF-8
  `subject` string. Replays keep `id`, and consumers deduplicate effects, skip unsupported types and accept unknown
  optional fields. `data` refers to people only by `user_id` and excludes email addresses, names, secrets, source
  code, testcase data and premium content. The encoded Kafka value is limited to 64 KiB (65,536 bytes).
- **Correlation** uses `X-Request-ID` from Envoy and gRPC metadata `x-request-id`. Events carry it as
  `correlationid` when there is an originating request.
- **gRPC errors** use canonical codes. Callers translate the code and keep the callee's message internal. Retry
  `Unavailable` or `DeadlineExceeded` within the deadline for read-only operations or operations whose contracts make retry safe.

When registering an event, record its trigger, producer, consumers, topic and subject/key rule. Link its versioned
`data` schema and synthetic examples. Check the envelope, key and byte limit separately from the payload schema.

## BREAKING or NON-BREAKING

Every contract change is labelled in its change and PR.

| Interface | NON-BREAKING | BREAKING ships as |
|---|---|---|
| REST `/api/v1` | New endpoint, response field, optional input or business code | Same PR and release as the website update; `/api/v2` only for clients outside this repository |
| Events | New optional field or new event type | Publish `.vN+1` alongside `.vN` for at least one release and until consumers migrate. Both representations keep the same `id` for the same fact. |
| gRPC | New field, RPC or enum value | New `v2` package; removed fields declared `reserved` |
| Judge messages | New optional field | Migration to the event envelope, with its own rollout plan |

See ADR-0005 §4 for the full definitions.
