"""Unit and integration tests for scripts/migrate.py (Task 12).

The unit tests are pure: `load()`, `pending()`, and the transaction-control stripper never
touch a database. The integration tests are skipped unless TEST_DATABASE_URL points at a
THROWAWAY Postgres; they drop and recreate the `public` schema.
"""

from __future__ import annotations

import hashlib
import importlib.util
import os
import sys
import threading
import time
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location(
    "migrate", Path(__file__).parent.parent / "scripts" / "migrate.py"
)
assert SPEC and SPEC.loader
migrate = importlib.util.module_from_spec(SPEC)
# Register before executing: @dataclass resolves annotations through sys.modules[__module__].
sys.modules[SPEC.name] = migrate
SPEC.loader.exec_module(migrate)

DSN = os.environ.get("TEST_DATABASE_URL")
requires_db = pytest.mark.skipif(not DSN, reason="TEST_DATABASE_URL not set")
MIGRATIONS = Path(__file__).resolve().parents[1] / "migrations"


def write(folder: Path, name: str, body: str = "SELECT 1;\n") -> Path:
    path = folder / name
    path.write_text(body, encoding="utf-8")
    return path


def versions(migrations: list[migrate.Migration]) -> list[str]:
    return [migration.version for migration in migrations]


# --- unit: discovery -----------------------------------------------------------------


def test_versions_sort_numerically_not_lexically(tmp_path: Path) -> None:
    write(tmp_path, "010_late.sql")
    write(tmp_path, "009_early.sql")
    write(tmp_path, "100_last.sql")

    assert versions(migrate.load(tmp_path)) == ["009_early", "010_late", "100_last"]


def test_load_records_the_sha256_of_each_file(tmp_path: Path) -> None:
    body = "CREATE TABLE t (id int);\n"
    write(tmp_path, "001_init.sql", body)

    [migration] = migrate.load(tmp_path)

    assert migration.version == "001_init"
    assert migration.checksum == hashlib.sha256(body.encode("utf-8")).hexdigest()


# --- unit: pending -------------------------------------------------------------------


def test_pending_ignores_applied_versions(tmp_path: Path) -> None:
    write(tmp_path, "001_first.sql")
    write(tmp_path, "002_second.sql")
    migrations = migrate.load(tmp_path)

    assert versions(migrate.pending({"001_first": None}, migrations)) == ["002_second"]


def test_checksum_mismatch_is_reported(tmp_path: Path) -> None:
    write(tmp_path, "001_first.sql")
    write(tmp_path, "002_second.sql")
    migrations = migrate.load(tmp_path)

    with pytest.raises(migrate.ChecksumMismatch) as caught:
        migrate.pending({"001_first": "0" * 64}, migrations)

    assert [version for version, _recorded, _actual in caught.value.mismatches] == ["001_first"]


def test_accept_checksums_does_not_raise(tmp_path: Path) -> None:
    write(tmp_path, "001_first.sql")
    write(tmp_path, "002_second.sql")
    migrations = migrate.load(tmp_path)

    assert versions(
        migrate.pending({"001_first": "0" * 64}, migrations, accept_checksums=True)
    ) == ["002_second"]


# --- unit: transaction control -------------------------------------------------------

DO_BLOCK = """BEGIN;
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'reader') THEN
    RAISE EXCEPTION 'missing role';
  END IF;
END
$$;
COMMIT;
"""


def test_strip_transaction_control_removes_an_outer_wrapper() -> None:
    stripped = migrate.strip_transaction_control(DO_BLOCK)
    lines = [line.strip() for line in stripped.splitlines()]

    assert "BEGIN;" not in lines
    assert "COMMIT;" not in lines
    assert "DO $$" in lines
    assert "END" in lines
    assert "$$;" in lines


@pytest.mark.parametrize(
    ("opening", "closing"),
    [
        ("BEGIN;", "COMMIT;"),
        ("BEGIN TRANSACTION;", "COMMIT TRANSACTION;"),
        ("BEGIN WORK;", "COMMIT WORK;"),
        ("START TRANSACTION;", "COMMIT;"),
    ],
)
def test_strip_transaction_control_accepts_wrapper_variants(opening: str, closing: str) -> None:
    sql = f"{opening}\nSELECT 1;\n{closing}\n"

    assert migrate.strip_transaction_control(sql).strip() == "SELECT 1;"


def test_strip_transaction_control_leaves_sql_without_control_statements() -> None:
    sql = "CREATE TABLE t (id int);\n"

    assert migrate.strip_transaction_control(sql).strip() == sql.strip()


def test_strip_transaction_control_keeps_text_inside_strings_and_comments() -> None:
    sql = "SELECT 'BEGIN;', $$COMMIT;$$; -- COMMIT;\n/* ROLLBACK; */\n"

    assert migrate.strip_transaction_control(sql).strip() == sql.strip()


@pytest.mark.parametrize(
    "statement",
    [
        "BEGIN;",
        "BEGIN TRANSACTION;",
        "START TRANSACTION;",
        "COMMIT;",
        "COMMIT TRANSACTION;",
        "COMMIT AND CHAIN;",
        "COMMIT AND NO CHAIN;",
        "END;",
        "END WORK;",
        "ROLLBACK;",
        "ROLLBACK AND NO CHAIN;",
        "ABORT;",
        "COMMIT PREPARED 'tx';",
        "ROLLBACK PREPARED 'tx';",
        "PREPARE TRANSACTION 'tx';",
    ],
)
def test_find_transaction_control_rejects_inner_statements(statement: str) -> None:
    sql = f"SELECT 1;\n{statement}\nSELECT 2;\n"

    leaked = migrate.find_transaction_control(migrate.strip_transaction_control(sql))

    assert leaked is not None
    assert leaked.startswith(statement.split()[0].rstrip(";"))


def test_find_transaction_control_ignores_quoted_and_commented_text() -> None:
    sql = (
        "SELECT 'COMMIT;';\n"
        "-- COMMIT;\n"
        "/* ROLLBACK; */\n"
        "DO $$ BEGIN NULL; END $$;\n"
        "SELECT $$END;$$;\n"
    )

    assert migrate.find_transaction_control(migrate.strip_transaction_control(sql)) is None


@pytest.mark.parametrize("tag", ["$é$", "$café$", "$日本$", "$_x$", "$$"])
def test_find_transaction_control_ignores_dollar_bodies_with_unicode_tags(tag: str) -> None:
    # PostgreSQL allows Unicode letters in dollar-quote tags, so the body must be skipped
    # whole even when it contains text that looks like transaction control.
    sql = f"SELECT {tag}SELECT 1;\nCOMMIT;\n{tag};\n"

    assert migrate.find_transaction_control(migrate.strip_transaction_control(sql)) is None
    stripped = migrate.strip_transaction_control(sql)
    assert f"COMMIT;\n{tag}" in stripped


def test_dollar_quote_tag_must_start_a_token() -> None:
    # `$` continues a preceding identifier, so `foo$é$` is not the start of a dollar quote.
    sql = "SELECT foo$é$;\nCOMMIT;\n"

    assert migrate.find_transaction_control(sql) == "COMMIT"


def test_find_transaction_control_ignores_rollback_to_savepoint() -> None:
    sql = "SAVEPOINT s;\nROLLBACK TO SAVEPOINT s;\nRELEASE SAVEPOINT s;\n"

    assert migrate.find_transaction_control(migrate.strip_transaction_control(sql)) is None


def test_strip_transaction_control_handles_comments_around_the_wrapper() -> None:
    sql = "-- leading\nBEGIN;\nSELECT 1;\nCOMMIT; -- trailing\n"

    stripped = migrate.strip_transaction_control(sql)

    assert "BEGIN" not in stripped
    assert "COMMIT" not in stripped
    assert "SELECT 1;" in stripped


# --- unit: parser-level regression cases (PR #44 review) -----------------------------


def test_find_transaction_control_ignores_dollar_bodies_with_emoji_tags() -> None:
    sql = "SELECT $🦊$COMMIT;$🦊$;\nCOMMIT;\n"

    assert migrate.find_transaction_control(sql) == "COMMIT"


@pytest.mark.parametrize(
    "opening",
    [
        "BEGIN READ ONLY;",
        "BEGIN ISOLATION LEVEL SERIALIZABLE;",
        "START TRANSACTION READ ONLY;",
        "START TRANSACTION ISOLATION LEVEL SERIALIZABLE;",
    ],
)
def test_transaction_modes_are_not_stripped_as_a_wrapper(opening: str) -> None:
    sql = f"{opening}\nSELECT 1;\nCOMMIT;\n"

    stripped = migrate.strip_transaction_control(sql)

    assert opening.rstrip(";") in stripped
    assert migrate.find_transaction_control(stripped) is not None


def test_commit_and_chain_is_not_stripped_as_a_wrapper() -> None:
    sql = "BEGIN;\nSELECT 1;\nCOMMIT AND CHAIN;\n"

    stripped = migrate.strip_transaction_control(sql)

    assert "COMMIT AND CHAIN" in stripped
    assert migrate.find_transaction_control(stripped) is not None


def test_escape_mode_carries_across_continued_string_literals() -> None:
    # `'b\''` continues `E'a'`, so the backslash still escapes the quote. The real COMMIT
    # must be the only transaction statement the parser sees.
    sql = "SELECT E'a'\n'b\\'';\nCOMMIT;\n"

    assert migrate.find_transaction_control(sql) == "COMMIT"


def test_combining_accent_keeps_a_dollar_tag_inside_an_identifier() -> None:
    # `x́$tag$` is one identifier; `$tag$` does not open a dollar-quoted string.
    sql = "SELECT x\u0301$tag$;\nCOMMIT;\n"

    assert migrate.find_transaction_control(sql) == "COMMIT"


def test_begin_atomic_body_is_one_statement() -> None:
    sql = "CREATE FUNCTION f() RETURNS int LANGUAGE SQL BEGIN ATOMIC SELECT 1; END;\n"

    assert migrate.find_transaction_control(sql) is None
    assert migrate.strip_transaction_control(sql).strip() == sql.strip()


@pytest.mark.parametrize(
    "sql",
    [
        # In U& strings a backslash introduces a Unicode escape, so `\'` is invalid SQL.
        "SELECT U&'x\\'';\n",
        # NBSP is not SQL whitespace, so this is a syntax error rather than `BEGIN;`.
        "BEGIN\u00a0;\nSELECT 1;\n",
    ],
)
def test_invalid_sql_is_rejected_instead_of_misparsed(sql: str) -> None:
    with pytest.raises(migrate.MigrationSyntaxError):
        migrate.strip_transaction_control(sql)


@pytest.mark.parametrize(
    "statement",
    [
        "SET standard_conforming_strings = off;",
        "SET LOCAL standard_conforming_strings = off;",
        "SET SESSION standard_conforming_strings = off;",
        "RESET standard_conforming_strings;",
        "RESET ALL;",
        "DISCARD ALL;",
    ],
)
def test_find_string_setting_change_rejects_parsing_changes(statement: str) -> None:
    assert migrate.find_string_setting_change(statement) is not None


@pytest.mark.parametrize(
    "sql",
    [
        "SET statement_timeout = 0;",
        "SET search_path = public;",
        "DISCARD PLANS;",
        "SELECT 'SET standard_conforming_strings = off;';",
    ],
)
def test_find_string_setting_change_allows_unrelated_statements(sql: str) -> None:
    assert migrate.find_string_setting_change(sql) is None


# --- unit: main() configuration failures ---------------------------------------------


def test_main_without_dsn_exits_2(monkeypatch: pytest.MonkeyPatch, capsys) -> None:
    monkeypatch.delenv("NEON_DATABASE_URL", raising=False)

    assert migrate.main([]) == 2
    assert "NEON_DATABASE_URL is not set" in capsys.readouterr().err


def test_main_refuses_a_pooled_dsn(monkeypatch: pytest.MonkeyPatch, capsys) -> None:
    monkeypatch.setenv(
        "NEON_DATABASE_URL", "postgresql://user:secret@ep-cool-name-123-pooler.eu.neon.tech/db"
    )

    assert migrate.main([]) == 2
    err = capsys.readouterr().err
    assert "refusing pooled DSN" in err
    assert "secret" not in err


def test_main_rejects_an_unknown_to_version(monkeypatch: pytest.MonkeyPatch, capsys) -> None:
    monkeypatch.setenv("NEON_DATABASE_URL", "postgresql://user:secret@db.example/jobs")

    assert migrate.main(["--to", "999_nope"]) == 2
    assert "unknown migration version" in capsys.readouterr().err


# --- integration: requires TEST_DATABASE_URL -----------------------------------------


psycopg = pytest.importorskip("psycopg")


@pytest.fixture
def runner(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point the runner at a copy of the real migrations, on an empty schema."""
    folder = tmp_path / "migrations"
    folder.mkdir()
    for path in MIGRATIONS.glob("*.sql"):
        (folder / path.name).write_text(path.read_text(encoding="utf-8"), encoding="utf-8")

    monkeypatch.setattr(migrate, "MIGRATIONS_DIR", folder)
    monkeypatch.setenv("NEON_DATABASE_URL", DSN or "")

    with psycopg.connect(DSN, autocommit=True) as conn:
        conn.execute("DROP SCHEMA IF EXISTS public CASCADE")
        conn.execute("CREATE SCHEMA public")
        # 002_roles.sql raises unless both roles exist (migrations/002_roles.sql:8-13).
        for role in ("jobs_publisher", "jobs_reader"):
            conn.execute(
                f"DO $$ BEGIN CREATE ROLE {role} LOGIN;"
                " EXCEPTION WHEN duplicate_object THEN NULL; END $$;"
            )
    return folder


def applied(conn: psycopg.Connection) -> list[tuple[str, bool]]:
    rows = conn.execute(
        "SELECT version, checksum IS NOT NULL FROM schema_migrations ORDER BY version"
    ).fetchall()
    return [(str(version), bool(has)) for version, has in rows]


@requires_db
def test_applies_from_zero_then_is_a_no_op(runner: Path, capsys) -> None:
    assert migrate.main([]) == 0
    assert "applied 007_integrity_constraints" in capsys.readouterr().out

    with psycopg.connect(DSN) as conn:
        assert conn.execute("SELECT to_regclass('public.jobs')").fetchone()[0] == "jobs"
        assert applied(conn) == [
            ("001_init", True),
            ("002_roles", True),
            ("003_profile", True),
            ("004_persona_rename", True),
            ("005_pg_stat_statements", True),
            ("006_role_timeouts", True),
            ("007_integrity_constraints", True),
        ]
        assert conn.execute(
            "SELECT extname FROM pg_extension WHERE extname = 'pg_stat_statements'"
        ).fetchone() == ("pg_stat_statements",)
        settings = dict(
            conn.execute(
                "SELECT rolname, rolconfig FROM pg_roles WHERE rolname LIKE 'jobs_%'"
            ).fetchall()
        )
    assert {
        "statement_timeout=15s",
        "lock_timeout=3s",
        "idle_in_transaction_session_timeout=60s",
    } <= set(settings["jobs_reader"])
    assert {"statement_timeout=120s", "lock_timeout=10s"} <= set(settings["jobs_publisher"])

    assert migrate.main([]) == 0
    assert "nothing to apply" in capsys.readouterr().out


@requires_db
def test_dry_run_reports_without_touching_the_database(runner: Path, capsys) -> None:
    assert migrate.main(["--dry-run"]) == 0
    out = capsys.readouterr().out
    assert "would apply 001_init" in out
    assert "would apply 007_integrity_constraints" in out

    with psycopg.connect(DSN) as conn:
        assert conn.execute("SELECT to_regclass('public.schema_migrations')").fetchone()[0] is None


@requires_db
def test_tampered_migration_exits_3_then_accept_checksums_exits_0(runner: Path, capsys) -> None:
    assert migrate.main([]) == 0
    capsys.readouterr()

    target = runner / "001_init.sql"
    target.write_text(target.read_text(encoding="utf-8") + "\n-- edited after apply\n", "utf-8")

    assert migrate.main([]) == 3
    assert "checksum mismatch for 001_init" in capsys.readouterr().err

    assert migrate.main(["--accept-checksums"]) == 0
    out = capsys.readouterr().out
    assert "accepted new checksum for 001_init" in out
    assert "nothing to apply" in out

    assert migrate.main([]) == 0


@requires_db
def test_backfills_checksums_for_a_legacy_schema(runner: Path, capsys) -> None:
    assert migrate.main(["--to", "001_init"]) == 0
    with psycopg.connect(DSN, autocommit=True) as conn:
        conn.execute("ALTER TABLE schema_migrations DROP COLUMN checksum")
    capsys.readouterr()

    # Dry-run must survive the missing column and must not add it back.
    assert migrate.main(["--dry-run"]) == 0
    out = capsys.readouterr().out
    assert "would apply 002_roles" in out
    assert "would apply 001_init" not in out

    assert migrate.main([]) == 0
    out = capsys.readouterr().out
    assert "backfilled checksum for 001_init" in out
    assert "applied 007_integrity_constraints" in out

    with psycopg.connect(DSN) as conn:
        assert applied(conn) == [
            ("001_init", True),
            ("002_roles", True),
            ("003_profile", True),
            ("004_persona_rename", True),
            ("005_pg_stat_statements", True),
            ("006_role_timeouts", True),
            ("007_integrity_constraints", True),
        ]


@requires_db
def test_to_stops_before_later_migrations(runner: Path, capsys) -> None:
    assert migrate.main(["--to", "001_init"]) == 0
    assert "applied 001_init" in capsys.readouterr().out

    with psycopg.connect(DSN) as conn:
        assert [version for version, _has in applied(conn)] == ["001_init"]

    assert migrate.main([]) == 0
    assert "applied 007_integrity_constraints" in capsys.readouterr().out


@requires_db
def test_accept_checksums_does_not_reach_past_to(runner: Path, capsys) -> None:
    assert migrate.main([]) == 0
    capsys.readouterr()

    target = runner / "003_profile.sql"
    target.write_text(target.read_text(encoding="utf-8") + "\n-- edited after apply\n", "utf-8")

    # `--to 001_init` promised to stop early, so it must not accept an edit to 003.
    assert migrate.main(["--to", "001_init", "--accept-checksums"]) == 0
    assert "accepted new checksum for 003_profile" not in capsys.readouterr().out

    # The mismatch is still recorded, so a plain run reports it.
    assert migrate.main([]) == 3
    assert "checksum mismatch for 003_profile" in capsys.readouterr().err


@requires_db
def test_invalid_utf8_in_a_migration_exits_2(runner: Path, capsys) -> None:
    (runner / "005_bad.sql").write_bytes(b"\xff\xfe\x00")

    assert migrate.main([]) == 2
    err = capsys.readouterr().err
    assert "005_bad.sql" in err
    assert "UnicodeDecodeError" in err


@requires_db
def test_migration_that_commits_itself_exits_4(runner: Path, capsys) -> None:
    # A COMMIT in the middle of the file would persist the CREATE TABLE and then end the
    # runner's transaction, leaving a half-applied version with no checksum row.
    (runner / "005_leak.sql").write_text(
        "CREATE TABLE leak_probe (id int);\nCOMMIT;\nSELECT 1;\n", encoding="utf-8"
    )

    assert migrate.main([]) == 4
    err = capsys.readouterr().err
    assert "005_leak" in err
    assert "contains transaction control" in err

    with psycopg.connect(DSN) as conn:
        assert "005_leak" not in {version for version, _has in applied(conn)}
        # The guard ran before execution, so the probe table was never created.
        assert conn.execute("SELECT to_regclass('public.leak_probe')").fetchone()[0] is None


@requires_db
def test_migration_that_disables_string_setting_at_runtime_exits_4(runner: Path, capsys) -> None:
    # `set_config` is not a SET statement, so only the re-check after execution can catch
    # it. The migration must roll back, including the setting change and its own row.
    for path in runner.glob("*.sql"):
        path.unlink()
    (runner / "005_setcfg.sql").write_text(
        "SELECT set_config('standard_conforming_strings', 'off', false);\n"
        "CREATE TABLE setcfg_probe (id int);\n",
        encoding="utf-8",
    )

    assert migrate.main([]) == 4
    err = capsys.readouterr().err
    assert "005_setcfg" in err
    assert "standard_conforming_strings" in err

    with psycopg.connect(DSN) as conn:
        assert "005_setcfg" not in {version for version, _has in applied(conn)}
        assert conn.execute("SELECT to_regclass('public.setcfg_probe')").fetchone()[0] is None
        assert (
            conn.execute("SELECT current_setting('standard_conforming_strings')").fetchone()[0]
            == "on"
        )


@requires_db
def test_runner_waits_for_the_advisory_lock_then_releases_it(runner: Path, capsys) -> None:
    lock = (migrate.LOCK_KEY,)
    outcomes: list[int] = []

    with psycopg.connect(DSN, autocommit=True) as holder:
        holder.execute("SELECT pg_advisory_lock(%s)", lock)
        thread = threading.Thread(target=lambda: outcomes.append(migrate.main([])))
        thread.start()
        try:
            time.sleep(0.3)
            # A second runner must block instead of racing through the same migrations.
            assert thread.is_alive()
            assert outcomes == []
        finally:
            holder.execute("SELECT pg_advisory_unlock(%s)", lock)

        thread.join(timeout=10)
        assert not thread.is_alive()
        assert outcomes == [0]

    with psycopg.connect(DSN, autocommit=True) as conn:
        acquired = conn.execute("SELECT pg_try_advisory_lock(%s)", lock).fetchone()[0]
        assert acquired is True
        conn.execute("SELECT pg_advisory_unlock(%s)", lock)
