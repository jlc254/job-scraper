"""Apply pending SQL migrations and record a SHA-256 checksum per version.

What: the supported way to apply `migrations/*.sql`. Each file runs in its own
transaction together with the `schema_migrations` row that records its checksum, so a
failure leaves the database exactly as it was before that file, and a hand-edited file
cannot masquerade as already applied.
Inputs: `NEON_DATABASE_URL` (owner role, DIRECT/non-pooled host) and `migrations/*.sql`.
Outputs: one line per action on stdout; problems go to stderr.
Failure behavior: 0 success (including nothing to apply), 2 configuration problem
(missing/pooled DSN, unknown `--to`, unreadable migrations, connection error),
3 checksum mismatch, 4 SQL failure. Connection strings are never printed.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

import psycopg
from psycopg.pq import TransactionStatus

MIGRATIONS_DIR = Path(__file__).resolve().parents[1] / "migrations"

# Arbitrary application-wide key so two runners cannot apply the same migration at once.
LOCK_KEY = 20_261_029

# `003` and `004` wrap their statements in BEGIN;/COMMIT; because they were written to be
# run by hand with psql. The runner owns the transaction, so those statements must go: the
# file's COMMIT would otherwise end the runner's transaction before the checksum row is
# written. Match whole lines only, so the `BEGIN` inside `DO $$ ... $$` (no semicolon) and
# any statement that merely starts with the word are left untouched. Trailing `-- comments`
# are tolerated because psql users often annotate these lines.
_TX_LINE = re.compile(
    r"^[ \t]*"
    r"(?:"
    r"BEGIN(?:[ \t]+(?:TRANSACTION|WORK))?"
    r"|START[ \t]+TRANSACTION"
    r"|COMMIT(?:[ \t]+(?:TRANSACTION|WORK))?"
    r")"
    r"[ \t]*;[ \t]*(?:--.*)?$",
    re.IGNORECASE,
)

BOOTSTRAP = """
CREATE TABLE IF NOT EXISTS public.schema_migrations (
  version     text PRIMARY KEY,
  applied_at  timestamptz NOT NULL DEFAULT now()
);
ALTER TABLE public.schema_migrations ADD COLUMN IF NOT EXISTS checksum text;
"""

UPSERT = """
INSERT INTO public.schema_migrations (version, checksum) VALUES (%s, %s)
ON CONFLICT (version) DO UPDATE SET checksum = EXCLUDED.checksum
"""


@dataclass(frozen=True)
class Migration:
    version: str
    path: Path
    checksum: str


class ChecksumMismatch(Exception):
    """A recorded checksum differs from the file's current bytes."""

    def __init__(self, mismatches: Sequence[tuple[str, str | None, str]]) -> None:
        super().__init__(f"{len(mismatches)} recorded checksum(s) do not match the files")
        self.mismatches = list(mismatches)


class TransactionControlLeaked(Exception):
    """A migration file ended the runner's transaction before the checksum could be written."""


def _checksum(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _sort_key(path: Path) -> tuple[int, str]:
    """Sort 009 before 010 and 100 after 010; unnumbered names go last, by name."""
    prefix, _, _ = path.stem.partition("_")
    try:
        return (int(prefix), path.name)
    except ValueError:
        return (sys.maxsize, path.name)


def load(folder: Path) -> list[Migration]:
    """Return every `*.sql` file in `folder`, in numeric order, with its checksum."""
    return [
        Migration(version=path.stem, path=path, checksum=_checksum(path))
        for path in sorted(folder.glob("*.sql"), key=_sort_key)
    ]


def _mismatches(
    applied: Mapping[str, str | None], migrations: Sequence[Migration]
) -> list[tuple[str, str | None, str]]:
    return [
        (migration.version, applied[migration.version], migration.checksum)
        for migration in migrations
        if applied.get(migration.version) not in (None, migration.checksum)
    ]


def pending(
    applied: Mapping[str, str | None],
    migrations: Sequence[Migration],
    *,
    accept_checksums: bool = False,
) -> list[Migration]:
    """Return the migrations not recorded as applied, raising on a checksum mismatch."""
    mismatches = _mismatches(applied, migrations)
    if mismatches and not accept_checksums:
        raise ChecksumMismatch(mismatches)
    return [migration for migration in migrations if migration.version not in applied]


def strip_transaction_control(sql: str) -> str:
    """Drop standalone transaction-control lines so the runner owns the transaction."""
    return "\n".join(line for line in sql.splitlines() if not _TX_LINE.match(line))


def _dsn_host(dsn: str) -> str:
    try:
        return urlsplit(dsn).hostname or ""
    except ValueError:
        return ""


def _connect(dsn: str) -> psycopg.Connection:
    return psycopg.connect(dsn, autocommit=True, connect_timeout=15)


def _applied(conn: psycopg.Connection) -> dict[str, str | None]:
    exists = conn.execute("SELECT to_regclass('public.schema_migrations')").fetchone()
    if not exists or exists[0] is None:
        return {}
    # A database migrated before this runner existed has no `checksum` column yet.
    # `--dry-run` must not add it, so read around its absence instead of bootstrapping.
    column = conn.execute(
        "SELECT 1 FROM information_schema.columns"
        " WHERE table_schema = 'public' AND table_name = 'schema_migrations'"
        " AND column_name = 'checksum'"
    ).fetchone()
    checksum_expr = "checksum" if column is not None else "NULL"
    rows = conn.execute(
        f"SELECT version, {checksum_expr} FROM public.schema_migrations"  # noqa: S608 - fixed literal
    ).fetchall()
    return {
        str(version): (None if checksum is None else str(checksum)) for version, checksum in rows
    }


def _backfill(
    conn: psycopg.Connection, applied: dict[str, str | None], migrations: Sequence[Migration]
) -> None:
    """Adopt an existing schema: record a checksum for versions applied before this runner."""
    for migration in migrations:
        if migration.version in applied and applied[migration.version] is None:
            conn.execute(
                "UPDATE public.schema_migrations SET checksum = %s WHERE version = %s",
                (migration.checksum, migration.version),
            )
            applied[migration.version] = migration.checksum
            print(f"backfilled checksum for {migration.version}")


def _accept(
    conn: psycopg.Connection,
    applied: dict[str, str | None],
    migrations: Sequence[Migration],
) -> None:
    for version, _recorded, actual in _mismatches(applied, migrations):
        conn.execute(
            "UPDATE public.schema_migrations SET checksum = %s WHERE version = %s",
            (actual, version),
        )
        applied[version] = actual
        print(f"accepted new checksum for {version}")


def _run(
    conn: psycopg.Connection,
    args: argparse.Namespace,
    migrations: Sequence[Migration],
) -> int:
    try:
        if not args.dry_run:
            with conn.transaction():
                conn.execute(BOOTSTRAP)
        applied = _applied(conn)
    except psycopg.Error as exc:
        print(f"could not read schema_migrations: {type(exc).__name__}", file=sys.stderr)
        return 4

    known = {migration.version for migration in migrations}
    for version in sorted(set(applied) - known):
        print(
            f"warning: {version} is recorded in schema_migrations but has no file",
            file=sys.stderr,
        )

    if not args.dry_run:
        try:
            with conn.transaction():
                _backfill(conn, applied, migrations)
        except psycopg.Error as exc:
            print(f"could not backfill checksums: {type(exc).__name__}", file=sys.stderr)
            return 4

    # `pending()` still sees every file, so drift outside the `--to` cutoff is reported
    # instead of silently passing a partial run.
    try:
        to_apply = pending(applied, migrations, accept_checksums=args.accept_checksums)
    except ChecksumMismatch as exc:
        for version, recorded, actual in exc.mismatches:
            print(
                f"checksum mismatch for {version}: recorded {recorded}, file {actual}",
                file=sys.stderr,
            )
        print(
            "verify the edit is intentional, then re-run with --accept-checksums",
            file=sys.stderr,
        )
        return 3

    # `--to` limits what is applied and what `--accept-checksums` may rewrite; a mismatch
    # after the cutoff must not be accepted by a run that promised to stop earlier.
    scope: Sequence[Migration] = migrations
    if args.to is not None:
        last = next(
            index for index, migration in enumerate(migrations) if migration.version == args.to
        )
        scope = migrations[: last + 1]
        allowed = {migration.version for migration in scope}
        to_apply = [migration for migration in to_apply if migration.version in allowed]

    if args.accept_checksums and not args.dry_run:
        try:
            with conn.transaction():
                _accept(conn, applied, scope)
        except psycopg.Error as exc:
            print(f"could not accept checksums: {type(exc).__name__}", file=sys.stderr)
            return 4

    if args.dry_run:
        for migration in to_apply:
            print(f"would apply {migration.version}")
        if not to_apply:
            print("nothing to apply")
        return 0

    if not to_apply:
        print("nothing to apply")
        return 0

    for migration in to_apply:
        try:
            sql = strip_transaction_control(migration.path.read_text(encoding="utf-8"))
            with conn.transaction():
                conn.execute(sql)
                if conn.info.transaction_status != TransactionStatus.INTRANS:
                    raise TransactionControlLeaked(migration.version)
                conn.execute(UPSERT, (migration.version, migration.checksum))
        except (OSError, UnicodeError) as exc:
            print(f"could not read {migration.path.name}: {type(exc).__name__}", file=sys.stderr)
            return 2
        except TransactionControlLeaked:
            print(
                f"migration {migration.version} ended the runner's transaction;"
                " remove BEGIN/COMMIT from the file",
                file=sys.stderr,
            )
            return 4
        except psycopg.Error as exc:
            print(f"migration {migration.version} failed: {exc}", file=sys.stderr)
            return 4
        print(f"applied {migration.version}")

    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Apply pending database migrations.")
    parser.add_argument("--dry-run", action="store_true", help="print what would run")
    parser.add_argument("--to", metavar="VERSION", help="stop after this version")
    parser.add_argument(
        "--accept-checksums",
        action="store_true",
        help="record the current file checksums after an intentional edit",
    )
    args = parser.parse_args(argv)

    dsn = os.environ.get("NEON_DATABASE_URL", "").strip()
    if not dsn:
        print("NEON_DATABASE_URL is not set", file=sys.stderr)
        return 2
    host = _dsn_host(dsn)
    if not host:
        print("NEON_DATABASE_URL is not a usable connection string", file=sys.stderr)
        return 2
    # A pooled (pgbouncer) host does not keep one session on one backend, so a transaction
    # that spans a migration and its checksum row is not guaranteed to be atomic.
    if "-pooler." in host:
        print("refusing pooled DSN; use the direct (non-pooled) host", file=sys.stderr)
        return 2

    try:
        migrations = load(MIGRATIONS_DIR)
    except OSError as exc:
        print(f"could not read migrations: {type(exc).__name__}", file=sys.stderr)
        return 2
    if not migrations:
        print(f"no migrations found in {MIGRATIONS_DIR}", file=sys.stderr)
        return 2
    if args.to is not None and args.to not in {migration.version for migration in migrations}:
        print(f"unknown migration version: {args.to}", file=sys.stderr)
        return 2

    try:
        conn = _connect(dsn)
    except (psycopg.Error, OSError) as exc:
        print(f"could not connect to the database: {type(exc).__name__}", file=sys.stderr)
        return 2

    with conn:
        # The connection is autocommit, so a transaction-scoped lock would be released
        # between files. A session lock covers the whole read-decide-apply sequence; two
        # runners can no longer both see the same migration as pending.
        try:
            conn.execute("SELECT pg_advisory_lock(%s)", (LOCK_KEY,))
        except psycopg.Error as exc:
            print(f"could not acquire migration lock: {type(exc).__name__}", file=sys.stderr)
            return 4

        try:
            return _run(conn, args, migrations)
        finally:
            try:
                conn.execute("SELECT pg_advisory_unlock(%s)", (LOCK_KEY,))
            except psycopg.Error:
                # The connection is closing; the server releases session locks with it.
                pass

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
