#!/usr/bin/env bash
# Run on a disposable PostgreSQL database selected by libpq environment settings.
set -euo pipefail

if [[ ${CONTEST_DISPOSABLE_SQL_FIXTURE:-} != 1 ]]; then
    printf '%s\n' 'Select a disposable database with libpq settings and set CONTEST_DISPOSABLE_SQL_FIXTURE=1.' >&2
    exit 2
fi

fixture_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
scratch=$(mktemp -d)
schema="contest_fixture_${$}_${RANDOM}"
holder_pid=
waiter_pid=
created=

psql_fixture() {
    psql -X -q -v ON_ERROR_STOP=1 "$@"
}

cleanup() {
    if [[ -n $holder_pid ]]; then kill "$holder_pid" 2>/dev/null || true; fi
    if [[ -n $waiter_pid ]]; then kill "$waiter_pid" 2>/dev/null || true; fi
    if [[ -n $created ]]; then
        psql_fixture -c "DROP SCHEMA $schema CASCADE" >/dev/null 2>&1 || true
    fi
    rm -rf -- "$scratch"
}
trap cleanup EXIT

psql_fixture -c "CREATE SCHEMA $schema"
created=1
export PGOPTIONS="${PGOPTIONS:-} -c search_path=$schema -c statement_timeout=15000"

psql_fixture -f "$fixture_dir/schema.sql"
psql_fixture -f "$fixture_dir/verify.sql"

await_advisory_lock() {
    psql_fixture -v application="$1" -v want_granted="$2" >/dev/null <<'SQL'
SELECT set_config('contest_fixture.application', :'application', false);
SELECT set_config('contest_fixture.want_granted', :'want_granted', false);
DO $$
DECLARE
    expires_at timestamptz := clock_timestamp() + interval '5 seconds';
BEGIN
    LOOP
        PERFORM pg_stat_clear_snapshot();
        EXIT WHEN EXISTS (
            SELECT 1 FROM pg_stat_activity a JOIN pg_locks l USING (pid)
             WHERE a.application_name = current_setting('contest_fixture.application')
               AND l.locktype = 'advisory'
               AND l.granted = current_setting('contest_fixture.want_granted')::boolean
        );
        IF clock_timestamp() >= expires_at THEN
            RAISE EXCEPTION 'contest fixture timed out observing advisory lock';
        END IF;
        PERFORM pg_sleep(0.01);
    END LOOP;
END;
$$;
SQL
}

mkfifo "$scratch/control"
PGAPPNAME="$schema-holder" psql_fixture <"$scratch/control" >"$scratch/holder.log" 2>&1 &
holder_pid=$!
exec 3>"$scratch/control"
cat >&3 <<'SQL'
BEGIN;
SELECT pg_advisory_xact_lock(hashtextextended(('00000000-0000-4000-8000-000000000001'::uuid)::text, 0));
SQL
await_advisory_lock "$schema-holder" true

PGAPPNAME="$schema-waiter" psql_fixture >"$scratch/waiter.log" 2>&1 3>&- <<'SQL' &
BEGIN;
CREATE TEMP TABLE cutoff AS
SELECT clock_timestamp() + interval '250 milliseconds' AS starts_at;
SELECT pg_advisory_xact_lock(hashtextextended(('00000000-0000-4000-8000-000000000001'::uuid)::text, 0));
SELECT require_fixture(
    (SELECT current_revision = 3 FROM contests WHERE id = '00000000-0000-4000-8000-000000000001'),
    'scope waiter observes committed reschedule'
);
SELECT require_fixture(
    (SELECT transaction_timestamp() < starts_at AND clock_timestamp() >= starts_at FROM cutoff),
    'post-lock database clock crosses cutoff during wait'
);
COMMIT;
SQL
waiter_pid=$!
await_advisory_lock "$schema-waiter" false
cat >&3 <<'SQL'
SELECT pg_sleep(0.3);
INSERT INTO contest_schedules VALUES (
    '00000000-0000-4000-8000-000000000001', 3,
    '{"Revision":3,"StartsAt":"2030-01-01T14:00:00Z"}'
);
UPDATE contests SET current_revision = 3 WHERE id = '00000000-0000-4000-8000-000000000001';
COMMIT;
SQL
exec 3>&-
if ! wait "$holder_pid"; then cat "$scratch/holder.log" >&2; exit 1; fi
holder_pid=
if ! wait "$waiter_pid"; then cat "$scratch/waiter.log" >&2; exit 1; fi
waiter_pid=
printf '%s\n' 'Contest candidate PostgreSQL fixture passed.'
