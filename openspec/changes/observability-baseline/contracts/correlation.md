# Correlation contract draft

Proposed NON-BREAKING. Approval and compatibility evidence remain pending.

## Legacy judge messages

Add optional `correlation_id` to both existing plain JSON JobMessage and ResultMessage, serialized as a string with omitempty. Preserve every existing field, required business validation, Kafka topic, submission-ID message key, AttemptID fencing and retry/offset behavior. This change introduces no CloudEvents envelope and no schema migration.

`correlation-extension.schema.json` describes only the additive property and allows all historical fields. It is a machine-readable extension fragment, not a replacement business schema. Producers emit a canonical lowercase 36-character UUID or omit the field. New consumers treat absent, null, empty, malformed, oversized and wrong-type diagnostic values as unusable, then use the canonical valid AttemptID as diagnostic fallback with source `legacy_attempt`. If neither identifier is valid, use safe broker coordinates without inventing authority.

Current json.Unmarshal ignores unknown fields, so old consumers tolerate the additive field. A string-typed field alone would make a wrong-type diagnostic value fail the entire decode. New decoding must tolerate this property independently, using a small raw-message field/custom decoder or equivalent while preserving all existing business-field errors. No arbitrary full payload logging. Relay inspection must publish original stored bytes even if diagnostic extraction fails.

| Producer | Consumer | Required fixture assertion |
|---|---|---|
| old | old | baseline business outcome and validation preserved |
| old | new | valid historical payload succeeds and derives attempt fallback |
| new | old | extra field ignored and existing business outcome preserved |
| new | new | exact valid correlation retained in job and result |

Run this matrix for both jobs and results with frozen old wire structs/fixtures from baseline `8c377b0`. Cover JSON marshal/unmarshal and null/empty/invalid/duplicate/wrong-type/oversized correlation. Duplicate JSON correlation properties are ambiguous and unusable. Keep decoding the business payload under the existing validation rules. Unknown unrelated fields retain existing tolerance.

Integration fixtures cover transaction rollback, persisted outbox bytes, relay restart, broker-acknowledged/status-write failure, job and result retries, result publisher reconstruction, failure results, DLT diagnostic fields, current-attempt persistence and stale/terminal ignore behavior. Correlation never changes business identity or makes a result acceptable. Old Worker reconstruction omits correlation, so full original HTTP correlation is accepted only after all participating components upgrade.

## HTTP and RPC metadata

Proposed NON-BREAKING diagnostic contract. Managed ingress supplies one normalized `X-Request-ID`, Go context carries it, and outgoing/incoming gRPC metadata uses `x-request-id`. Values are exactly one canonical UUID. Missing/malformed/duplicate metadata creates one safe operation identifier at ingress. Existing outgoing metadata is copied and retained while this key is set to one value. Neither transport field authorizes identity.

Gateway access logs use the final identifier and bounded route name. No gateway route or public API body changes are planned. Verify edge ID behavior through the pinned proxy chain and preserve JWT header sanitation, local replies, deadlines and stream flushing. Direct internal diagnostic metadata acceptance does not authorize forged identity headers.

RPC completion fields are rpc_method, rpc_direction, destination_service, grpc_code, duration_ms and outcome. Streaming completion records once at terminal completion or cancellation. No proto change.

## Private metrics interface

Proposed NON-BREAKING internal-only addition. The design's Metrics contract names measurements and bounded labels, process scope, freshness and histogram units. Private metrics listeners are reachable only by the configured collector and authorized management path. No gateway route inventory entry is added. Existing application health and response contracts are preserved.

## Expanded immutable release

Proposed NON-BREAKING versioned reader extension. The existing release v1 record and exact workload sets retain their historical meaning. Introduce a separately identified v2 format for the four monitoring workload digests and their configuration identities, including the derived Grafana image containing the pinned plugin. Strict readers explicitly dispatch by format and reject unknown versions, missing/extra workload names, altered configs, template digests or executor identities.

The v2 format retains canonical source, merge/CI provenance, environment configuration digests, migration artifacts and owning schema versions. The proposed discriminator is `application/vnd.astracode.release.v2+json`. Freeze its exact serialization in Task 1's reviewed fixture before implementation. Existing v1 bundles remain valid rollback inputs only under their original compatibility checks. Test old/new reader combinations, refusal by old readers before activation, protected reader prerequisite installation, new-reader v1 rollback and v2 mutation rejection. Reader rollout must precede expanded bundle selection.
