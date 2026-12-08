# progress.md — add-moderation-notifications

## Verified state

- B01 is the sole accepted task (1/7), with tested source `436c733` and receipt `44fd2d2`. Git confirmed a clean starting tree and preserved checkpoints `dde1175`, `43814f8`, and `ada307e`. Gate 1, the DEV-READY base, and implementation base `b058120` remain recorded.
- B06 test source `bb7b2c9cb13702d7015e9ca6ebedd32e3ae7df33`. Notification Go 1.25.8 tests, race, and vet passed. Kafka/PostgreSQL/digest packages passed 10 focused race runs. The moderation Foundation unit slice passed under race.
- `TestModerationClaimPassesOnlyControlledEvidence` and `TestModerationFixtureRecordsDecode` passed. Both fixture binaries cross-compiled for Linux amd64. The three SQL groups and the Kafka group reported SKIP without enrolled fixtures, so live results remain pending.
- Strict OpenSpec passed 21/21. Contract/lifecycle validators and whitespace checks passed. Repository quick/full hit existing Windows launch-guard and logger cleanup failures.

## B06 runner registration

- PostgreSQL schema2, package `./services/notification/internal/adapter/outbound/persistence/postgres`, file `moderation_live_test.go`. Register `TestModerationSQLAtomicity`, `TestModerationSQLReplayAndConflict`, and `TestModerationSQLPrivacy`. They use the existing fixture enrollment and `notification_app` role.
- Kafka, package `./services/notification/internal/adapter/inbound/kafka`, file `moderation_broker_live_test.go`. Register `TestModerationKafkaRebalanceReplayAndHold`. It uses real Kafka broker offsets and group generations with an in-memory transaction double and requires an empty `astracode.problem.events` partition and a registered single-loopback-broker fixture.
- The Kafka test reads `NOTIFICATION_TEST_KAFKA_PORT`, `NOTIFICATION_TEST_KAFKA_CLUSTER_ID`, `NOTIFICATION_TEST_SOURCE`, `NOTIFICATION_FIXTURE_ALLOW`, and `NOTIFICATION_RESOURCE_AUTH_REF`. Configure Kafka's offsets-topic replication factor for one broker. Registration and a bounded independent Linux/WSL fixture run remain pending.
- Preparation follows the [standing B06 authorization](https://github.com/nvawntien/astracode/pull/100#issuecomment-7519920331). The central selector harness and production sources remain at their existing checkpoint.

## Tests held for persistence decisions

- **observed_at precision** — planned count and directory round-trip and identical-replay cases with sub-microsecond timestamps. The wire and local doubles preserve nanoseconds. Decide how `FreezeEvidence`/`LoadEvidence` will preserve the value before writing the live assertions.
- **Promotion and wiring** — planned B02 durable sanitized incident and controlled recovery; B03/B05 live session fencing, durable request and budget reuse, sealed evidence, per-recipient atomicity, cutoff during blocking locks, and primary recovery of admitted commits. These require the promoted feature storage path.

## Remaining acceptance

- B06 still needs non-skipped PostgreSQL and Kafka results, promoted digest cases, and owning log/metric privacy evidence. The current SQL privacy case inspects stored rows and runtime privileges; the local case covers the consumer's storage port.
- B04 still needs owning Auth/Problem/Quiz conformance, remote service ACL and capacity proof. B07 still needs the feature evidence, exact-head CI and independent review. F-READY remains unpublished.
