#!/usr/bin/env bash
# Notification owning fixture only. Never accepts a caller DSN, database name or Docker host.
set -euo pipefail
set +x
umask 077
cd "$(dirname "$0")/.."
[[ ${NOTIFICATION_FIXTURE_ALLOW:-0} == 1 && ${NOTIFICATION_RESOURCE_AUTH_REF:-} != '' ]] || {
  echo 'Separate resource opt-in and authorization reference required.' >&2; exit 1;
}
case ${SLICE:-foundation} in foundation|inbox|moderation|realtime) ;; *) echo 'Unknown Notification slice' >&2; exit 1;; esac
[[ -z ${DOCKER_HOST:-} && -z ${DOCKER_TLS_VERIFY:-} && $(docker context inspect default --format '{{.Endpoints.docker.Host}}') == unix:///var/run/docker.sock ]] || exit 1
# Cooperating owning fixtures should take this same lock. Existing suites are also checked before starting.
if [[ ${NOTIFICATION_FIXTURE_ENROLLED:-0} != 1 ]]; then
  exec 9>/tmp/astracode-owning-postgres-fixtures.lock
  flock -n 9 || { echo 'Another owning fixture holds the resource window' >&2; exit 1; }
  if docker --context default ps --format '{{.Labels}}' | grep -Eq 'astracode.disposable|astracode.notification.fixture'; then
    echo 'Another active disposable fixture; coordinate before retrying.' >&2; exit 1
  fi
  state=$(mktemp -d /tmp/astracode-notification-pg.XXXXXXXX)
  python3 scripts/notification/prepare-goose.py "$state/goose" > "$state/tool.log"
  (cd services/notification && GOTOOLCHAIN=go1.25.8 go test -race -c -o "$state/tests" ./internal/adapter/outbound/persistence/postgres)
  export NOTIFICATION_FIXTURE_ENROLLED=1 NOTIFICATION_FIXTURE_STATE="$state"
  # Cleanup gets the final five seconds of the separately authorized five-minute window.
  exec timeout --signal=TERM --kill-after=5s 295s bash "$0"
fi
state=$NOTIFICATION_FIXTURE_STATE
fixture=
cleanup() {
  result=$?
  trap - EXIT
  if [[ -n $fixture ]]; then
    docker --context default rm -f "$fixture" > "$state/cleanup.log" 2>&1 || result=1
    if docker --context default inspect "$fixture" >/dev/null 2>&1; then result=1; fi
  fi
  printf 'result=%s cleanup_verified=%s\n' "$result" "$([[ $result == 0 ]] && echo true || echo 'inspect cleanup.log')" >> "$state/receipt.txt"
  echo "Notification fixture evidence: $state"
  exit "$result"
}
trap cleanup EXIT
trap 'exit 124' TERM INT
source_sha=$(git rev-parse HEAD)
[[ -z $(git status --porcelain -- services/notification scripts/test-notification-postgres.sh scripts/notification/prepare-goose.py) ]] || { echo 'Commit fixture sources before execution' >&2; exit 1; }
export NOTIFICATION_TEST_SOURCE=$source_sha
POSTGRES_PASSWORD=$(openssl rand -hex 24)
export POSTGRES_PASSWORD
fixture=$(docker --context default run -d --rm --cpus=1 --memory=512m --memory-swap=512m --pids-limit=128 --shm-size=64m \
 --publish 127.0.0.1::5432 --tmpfs /var/lib/postgresql/data:rw,nosuid,nodev,size=268435456 \
 --label "astracode.notification.fixture=$source_sha" -e POSTGRES_PASSWORD postgres:15.6-alpine)
for _ in {1..60}; do
  if docker --context default exec "$fixture" pg_isready -U postgres >/dev/null 2>&1; then break; fi
  sleep .25
done
endpoint=$(docker --context default port "$fixture" 5432/tcp)
[[ $endpoint =~ ^127\.0\.0\.1:([0-9]+)$ ]] || exit 1
export NOTIFICATION_TEST_PORT=${BASH_REMATCH[1]}
docker --context default exec "$fixture" createdb -U postgres notification_db
export PGPASSWORD=$POSTGRES_PASSWORD
owner_dsn="host=127.0.0.1 port=$NOTIFICATION_TEST_PORT user=postgres dbname=notification_db sslmode=disable connect_timeout=2"
"$state/goose" -dir services/notification/migrations postgres "$owner_dsn" up > "$state/migration.log" 2>&1
export NOTIFICATION_TEST_PASSWORD
NOTIFICATION_TEST_PASSWORD=$(openssl rand -hex 24)
docker --context default exec -i "$fixture" psql -X -v ON_ERROR_STOP=1 -U postgres -d notification_db \
 -v pw="$NOTIFICATION_TEST_PASSWORD" -v marker="AstraCode disposable Notification fixture:$source_sha" > "$state/roles.log" <<'SQL'
CREATE ROLE notification_app LOGIN PASSWORD :'pw';
REVOKE ALL ON DATABASE notification_db FROM PUBLIC;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT CONNECT ON DATABASE notification_db TO notification_app;
GRANT USAGE ON SCHEMA public TO notification_app;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO notification_app;
GRANT INSERT ON event_receipts,effect_receipts,recipient_state,inbox_items,channel_deliveries,
 reminder_fact_aliases,delivery_attempts,attempt_evidence,digest_batches,digest_recipients,transport_dispositions TO notification_app;
GRANT UPDATE(version) ON recipient_state TO notification_app;
GRANT UPDATE(read_at) ON inbox_items TO notification_app;
GRANT UPDATE ON channel_deliveries,delivery_attempts,digest_batches,digest_recipients TO notification_app;
GRANT UPDATE(category) ON transport_dispositions TO notification_app;
ALTER ROLE notification_app SET statement_timeout='2s';
ALTER ROLE notification_app SET lock_timeout='500ms';
COMMENT ON DATABASE notification_db IS :'marker';
SQL
printf 'source_sha=%s\nauthorization=%s\nlimits=1container,1CPU,512MiB,300s,tmpfs-only\nfixture=%s\n' "$source_sha" "$NOTIFICATION_RESOURCE_AUTH_REF" "$fixture" > "$state/receipt.txt"
"$state/tests" -test.run '^TestFoundationSchemaInvariants$' -test.v -test.timeout=100s | tee "$state/test.log"
! grep -q -- '--- SKIP' "$state/test.log"
grep -q -- '--- PASS: TestFoundationSchemaInvariants ' "$state/test.log"
docker --context default exec "$fixture" psql -X -v ON_ERROR_STOP=1 -U postgres -d notification_db -c 'UPDATE goose_db_version SET version_id=2 WHERE id=(SELECT max(id) FROM goose_db_version)' >> "$state/migration.log"
NOTIFICATION_TEST_VERSION_REJECT=1 "$state/tests" -test.run '^TestFoundationVersionMismatch$' -test.v -test.timeout=10s | tee "$state/version-test.log"
! grep -q -- '--- SKIP' "$state/version-test.log"
grep -q -- '--- PASS: TestFoundationVersionMismatch ' "$state/version-test.log"
docker --context default exec "$fixture" psql -X -v ON_ERROR_STOP=1 -U postgres -d notification_db -c 'UPDATE goose_db_version SET version_id=1 WHERE id=(SELECT max(id) FROM goose_db_version)' >> "$state/migration.log"
"$state/goose" -dir services/notification/migrations postgres "$owner_dsn" down >> "$state/migration.log" 2>&1
"$state/goose" -dir services/notification/migrations postgres "$owner_dsn" up >> "$state/migration.log" 2>&1
# Role grants were deliberately not part of Goose DDL; down/up removes them, requiring explicit regrant.
# Verify rollback/reapply owning structure using the migration identity, never runtime DDL.
docker --context default exec "$fixture" psql -X -v ON_ERROR_STOP=1 -U postgres -d notification_db \
 -c "SELECT 1/((count(*)=11)::int) AS owning_tables_restored FROM pg_tables WHERE schemaname='public' AND tablename<>'goose_db_version'" >> "$state/migration.log"
echo 'migration_up_down_up=passed' >> "$state/receipt.txt"
