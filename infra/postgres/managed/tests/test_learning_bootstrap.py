"""Run with python3 -B against the locally cached managed PostgreSQL and Goose images."""

from contextlib import ExitStack
from hashlib import sha256
from pathlib import Path
import secrets
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
import uuid


MANAGED = Path(__file__).resolve().parents[1]
MIGRATIONS = MANAGED.parents[2] / "services/learning/migrations"
MIGRATION = "00001_initial_schema.sql"
SCHEMA_HASH = "1e5edc33802a8f23107079cbe4c5ecfa3227d887edd88e993d0c18a5fd72ebb2"
POSTGRES = "postgres:15.6-alpine@sha256:8a8d55343d6fc456cb183453e3094ff140b984157b36b48f817dd581654f2aec"
GOOSE = "ghcr.io/pressly/goose:v3.30.0@sha256:be517314f6a530e7e8eb2b026e3607b05ca92742a791e64fb79901d9618f2236"
TABLES = ("learning_roadmaps", "learning_progress", "learning_solved_items")

sys.path.insert(0, str(MANAGED))
from coordinator import Session, password_verifier


def run(*args, data=None):
    result = subprocess.run(args, input=data, capture_output=True, text=True, timeout=60)
    if result.returncode:
        # psql diagnostics can include the supplied verifier. Keep output private.
        raise RuntimeError(f"fixture {args[1]} exited with status {result.returncode}")
    return result.stdout.strip()


def psql(base, db, who="postgres"):
    connection = [] if who == "postgres" else ["-h", "127.0.0.1"]
    return [
        *base, "psql", "-XqwAt", "-v", "ON_ERROR_STOP=1", "-v", "VERBOSITY=verbose",
        "-U", who, "-d", db, *connection,
    ]


def sql(base, db, statement, *, who="postgres", denied=None, message=None):
    command = psql(base, db, who)
    if denied is None:
        return run(*command, data=statement)
    result = subprocess.run(command, input=statement, capture_output=True, text=True, timeout=15)
    assert result.returncode == 3 and f"ERROR:  {denied}:" in result.stderr, (
        f"expected SQLSTATE {denied} as {who} in {db}, exit {result.returncode}"
    )
    if message:
        assert message in result.stdout or message in result.stderr, message


class FixtureSession(Session):
    def __init__(self, base):
        self.owner = "learning"
        self.child = subprocess.Popen(
            psql(base, "learning_db", "astra_fence_service"),
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            text=True, bufsize=1,
        )


def check_bootstrap(base, system_id):
    script = "\\i /managed/learning-bootstrap.sql"
    sql(base, "postgres", "\\set expected_system_id 0\n" + script, denied="22012",
        message="Managed bootstrap refused the database, cluster identity or bootstrap role.")
    db_exists = "SELECT EXISTS (SELECT FROM pg_database WHERE datname='learning_db')"
    roles = "SELECT count(*) FROM pg_roles WHERE rolname IN ('learning_owner','learning_runtime')"
    assert sql(base, "postgres", db_exists) == "f"
    assert sql(base, "postgres", roles) == "0"

    sql(base, "postgres", "CREATE ROLE learning_runtime NOLOGIN")
    bound_script = f"\\set expected_system_id {system_id}\n" + script
    sql(base, "postgres", bound_script, denied="22012",
        message="Existing unbound database or role requires reviewed adoption.")
    assert sql(base, "postgres", db_exists) == "f"
    assert sql(base, "postgres", roles) == "1"
    assert sql(base, "postgres", """
        SELECT shobj_description(oid,'pg_authid') IS NULL AND NOT rolcanlogin
        FROM pg_roles WHERE rolname='learning_runtime';
    """) == "t"
    sql(base, "postgres", "DROP ROLE learning_runtime")
    sql(base, "postgres", bound_script)
    print("PASS Learning bootstrap wrong-cluster and unbound-role refusals")


def provision_login(base, db, script, system_id, verifier, variables=""):
    sql(base, db, f"\\set expected_system_id {system_id}\n{variables}"
        f"\\set verifier '{verifier}'\n\\i /managed/{script}.sql")


def migrate_learning(base, control, system_id, attempt, writer_password):
    db = "learning_db"
    assert control.preflight(system_id) is None
    assert control.query("SELECT astra_control.history()") == "[]"
    writer = f"learning_m_{attempt.hex}"
    assert control.query(f"SELECT astra_control.prepare('{attempt}', now()+interval '5 min', "
                         f"'{password_verifier(writer_password)}')") == writer
    control.query(f"SELECT astra_control.record_file('{attempt}','{MIGRATION}','{SCHEMA_HASH}')")

    # The prepared login can assume the owner role. Its DDL must still hit the event trigger.
    sql(base, db, "SET ROLE learning_owner; CREATE TABLE public.unclaimed_fixture(id int);",
        who=writer, denied="P0001", message="writer fence lost")
    assert sql(base, db, "SELECT to_regclass('public.unclaimed_fixture') IS NULL") == "t"
    control.query(f"SELECT astra_control.renew('{attempt}',now()+interval '15 seconds')")
    sql(base, db, f"SELECT astra_control.claim('{attempt}')", who=writer)
    run(*base, "env", f"PGUSER={writer}", "PGHOST=127.0.0.1", "PGCONNECT_TIMEOUT=5",
        "PGOPTIONS=-c role=learning_owner -c search_path=public",
        "goose", "-dir", "/learning-migrations", "postgres", f"dbname={db}", "up-to", "1")
    control.query(f"SELECT astra_control.seal('{attempt}')")
    assert control.query("SELECT astra_control.history()::text") == "[[0, true], [1, true]]"
    control.verify_files({MIGRATION: SCHEMA_HASH}, 1)
    assert control.query("""
        SELECT count(*) > 0 AND bool_and(relowner = 'learning_owner'::regrole)
        FROM pg_class WHERE relnamespace='public'::regnamespace
    """) == "t"

    # A separate object distinguishes exact Learning grants from generic schema-wide DML.
    sql(base, db, "SET ROLE learning_owner; CREATE TABLE public.unrelated_fixture(id bigserial);")
    control.query(f"BEGIN; SELECT astra_control.allow_runtime(); SELECT astra_control.finish('{attempt}'); COMMIT")
    assert control.query("SELECT count(*) FROM astra_control.migration_fence") == "0"
    assert sql(base, db, f"SELECT to_regrole('{writer}') IS NULL") == "t"
    print("PASS Learning writer fence and official Goose schema 00001")


def check_learning_grants(base):
    db = "learning_db"
    login = "learning_service"
    assert sql(base, db, """
        SELECT current_user = 'learning_service' AND rolcanlogin AND rolinherit
            AND NOT (rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication OR rolbypassrls)
            AND (SELECT array_agg(rolname ORDER BY rolname) FROM pg_roles
                 WHERE oid <> r.oid AND pg_has_role(oid,'MEMBER')) = ARRAY['learning_runtime'::name]
            AND NOT EXISTS (SELECT FROM pg_auth_members WHERE member=r.oid AND admin_option)
            AND NOT EXISTS (SELECT FROM pg_class WHERE relowner=r.oid)
            AND NOT EXISTS (SELECT FROM pg_namespace WHERE nspowner=r.oid)
            AND NOT EXISTS (SELECT FROM pg_database WHERE datdba=r.oid)
            AND NOT has_schema_privilege('public','CREATE')
            AND NOT has_database_privilege(current_database(),'CREATE,TEMP')
        FROM pg_roles r WHERE rolname=current_user;
    """, who=login) == "t"
    grants = sql(base, db, """
        SELECT relname || ':' || coalesce(string_agg(privilege,',' ORDER BY privilege) FILTER
            (WHERE has_table_privilege(c.oid, privilege)), '')
        FROM pg_class c CROSS JOIN unnest(ARRAY[
            'SELECT','INSERT','UPDATE','DELETE','TRUNCATE','REFERENCES','TRIGGER',
            'SELECT WITH GRANT OPTION','INSERT WITH GRANT OPTION','UPDATE WITH GRANT OPTION',
            'DELETE WITH GRANT OPTION']) AS privilege
        WHERE relnamespace='public'::regnamespace AND relkind='r'
        GROUP BY c.oid,relname ORDER BY relname;
    """, who=login)
    assert grants.splitlines() == ["goose_db_version:SELECT",
        *(f"{name}:DELETE,INSERT,SELECT,UPDATE" for name in sorted(TABLES)), "unrelated_fixture:"]
    assert sql(base, db, """
        SELECT NOT has_any_column_privilege('public.goose_db_version','INSERT,UPDATE,REFERENCES')
           AND NOT has_any_column_privilege('public.unrelated_fixture','SELECT,INSERT,UPDATE,REFERENCES');
    """, who=login) == "t"
    assert sql(base, db, """
        SELECT count(*)=2 AND bool_and(NOT has_sequence_privilege(oid,'SELECT,UPDATE,USAGE'))
        FROM pg_class WHERE relnamespace='public'::regnamespace AND relkind='S';
    """, who=login) == "t"
    assert sql(base, db, "SELECT version_id FROM public.goose_db_version ORDER BY id", who=login) == "0\n1"

    # Exercise actual runtime DML with rollback, including reads of each inserted row.
    for table, values, update in (
        ("learning_roadmaps", "'roadmap','Fixture','owner','dsa',false,'[{}]'", "published=true"),
        ("learning_progress", "'reader','roadmap',false,'{}'", "followed=true"),
        ("learning_solved_items", "'reader','problem','item'", "item_id='updated'"),
    ):
        assert sql(base, db, f"""
            BEGIN;
            INSERT INTO public.{table} VALUES ({values});
            SELECT count(*) FROM public.{table};
            UPDATE public.{table} SET {update} RETURNING 1;
            DELETE FROM public.{table} RETURNING 1;
            ROLLBACK;
        """, who=login) == "1\n1\n1"
    for statement in (
        "CREATE TABLE public.runtime_ddl(id int)",
        "ALTER TABLE public.learning_roadmaps ADD COLUMN unwanted int",
        "TRUNCATE public.learning_progress",
        "INSERT INTO public.goose_db_version(id,version_id,is_applied) VALUES (100,100,true)",
        "UPDATE public.goose_db_version SET is_applied=false WHERE version_id=1",
        "DELETE FROM public.goose_db_version WHERE version_id=1",
        "SET ROLE learning_owner",
    ):
        sql(base, db, statement, who=login, denied="42501")
    print("PASS Learning runtime exact DML, read-only Goose history and denied privileged operations")


def check_legacy_grants(base, system_id, verifier):
    provision_login(base, "auth_db", "runtime-login", system_id, verifier, "\\set owner auth\n")
    sql(base, "auth_db", """
        SET ROLE auth_owner;
        CREATE TABLE public.auth_fixture(id bigserial);
        CREATE TABLE public.goose_db_version(id bigserial);
    """)
    sql(base, "auth_db", "SELECT astra_control.allow_runtime()", who="astra_fence_service")
    assert sql(base, "auth_db", """
        INSERT INTO public.auth_fixture DEFAULT VALUES RETURNING id;
        UPDATE public.auth_fixture SET id=id RETURNING id;
        DELETE FROM public.auth_fixture RETURNING id;
        SELECT count(*) FROM public.goose_db_version;
        SELECT NOT has_table_privilege('public.goose_db_version','INSERT,UPDATE,DELETE,TRUNCATE')
           AND NOT has_sequence_privilege('public.goose_db_version_id_seq','SELECT,UPDATE,USAGE');
    """, who="auth_service") == "1\n1\n1\n0\nt"
    print("PASS Auth legacy runtime table and sequence grants")


def main():
    if not __debug__:
        raise RuntimeError("run this fixture with Python assertions enabled")
    assert sha256((MIGRATIONS / MIGRATION).read_bytes()).hexdigest() == SCHEMA_HASH
    assert list(MIGRATIONS.glob("*.sql")) == [MIGRATIONS / MIGRATION]
    with TemporaryDirectory() as temp, ExitStack() as cleanup:
        bootstrap = Path(temp) / "bootstrap"
        bootstrap.write_text(secrets.token_hex(32))
        bootstrap.chmod(0o644)  # The private temp directory protects the container-readable file.
        passfile = Path(temp) / "pgpass"
        passfile.touch(mode=0o600)
        fence_password, runtime_password, auth_password, writer_password = (
            secrets.token_hex(32) for _ in range(4)
        )
        attempt = uuid.uuid4()
        passfile.write_text(
            f"127.0.0.1:5432:*:astra_fence_service:{fence_password}\n"
            f"127.0.0.1:5432:learning_db:learning_service:{runtime_password}\n"
            f"127.0.0.1:5432:auth_db:auth_service:{auth_password}\n"
            f"127.0.0.1:5432:learning_db:learning_m_{attempt.hex}:{writer_password}\n"
        )

        donor = run("docker", "create", "--pull=never", "--network=none", GOOSE)
        cleanup.callback(run, "docker", "rm", donor)
        goose = Path(temp) / "goose"
        run("docker", "cp", f"{donor}:/usr/local/bin/goose", str(goose))
        container = run(
            "docker", "run", "-d", "--rm", "--pull=never", "--network=none",
            "--tmpfs", "/var/lib/postgresql/data",
            "-e", "POSTGRES_PASSWORD_FILE=/fixture-bootstrap",
            "-e", "PGPASSFILE=/fixture-pgpass",
            "-v", f"{bootstrap}:/fixture-bootstrap:ro", "-v", f"{passfile}:/fixture-pgpass:ro",
            "-v", f"{goose}:/usr/local/bin/goose:ro", "-v", f"{MANAGED}:/managed:ro",
            "-v", f"{MIGRATIONS}:/learning-migrations:ro",
            POSTGRES, "-c", "log_min_messages=panic",
        )
        cleanup.callback(run, "docker", "stop", container)
        base = ["docker", "exec", "-i", container]
        for _ in range(100):
            result = subprocess.run([*base, "pg_isready", "-h", "127.0.0.1"],
                                    capture_output=True, timeout=5)
            if result.returncode == 0:
                break
            time.sleep(0.15)
        else:
            raise RuntimeError("fixture PostgreSQL did not start")
        assert sql(base, "postgres", "SHOW server_version_num") == "150006"
        assert run(*base, "goose", "-version") == "goose version: v3.30.0"
        system_id = sql(base, "postgres", "SELECT system_identifier FROM pg_control_system()")
        sql(base, "postgres", f"\\set expected_system_id {system_id}\n\\i /managed/bootstrap.sql")
        check_bootstrap(base, system_id)
        provision_login(base, "postgres", "fencer-login", system_id, password_verifier(fence_password))
        provision_login(base, "learning_db", "runtime-login", system_id,
                        password_verifier(runtime_password), "\\set owner learning\n")
        control = FixtureSession(base)
        cleanup.callback(control.close)
        migrate_learning(base, control, system_id, attempt, writer_password)
        check_learning_grants(base)
        check_legacy_grants(base, system_id, password_verifier(auth_password))
    assert sha256((MIGRATIONS / MIGRATION).read_bytes()).hexdigest() == SCHEMA_HASH


if __name__ == "__main__":
    main()
