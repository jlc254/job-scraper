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

MIGRATIONS_DIR = Path(__file__).resolve().parents[1] / "migrations"

# Arbitrary application-wide key so two runners cannot apply the same migration at once.
LOCK_KEY = 20_261_029

# `003` and `004` wrap their statements in BEGIN;/COMMIT; because they were written to be
# run by hand with psql. The runner owns the transaction, so a leading BEGIN and a trailing
# COMMIT are stripped. Any *other* top-level transaction-control statement is refused
# before it runs: a stray COMMIT would persist part of a migration without its checksum row,
# and it cannot be undone after the fact.
#
# Scanning is lexer-aware so text inside single-quoted strings, dollar-quoted bodies (such
# as `DO $$ ... $$`), double-quoted identifiers, and comments is never mistaken for SQL.
#
# A dollar-quote tag follows PostgreSQL's unquoted-identifier rules except that it cannot
# contain `$`: it starts with a letter (Unicode letters included) or `_`. `[^\W\d]` is the
# Unicode-aware "word character that is not a digit" equivalent of that start class.
_DOLLAR_TAG = re.compile(r"\$([^\W\d]\w*)?\$")

_WRAPPER_BEGIN = re.compile(
    r"^(?:BEGIN(?:\s+(?:TRANSACTION|WORK))?|START\s+TRANSACTION)$", re.IGNORECASE
)
_WRAPPER_COMMIT = re.compile(r"^COMMIT(?:\s+(?:TRANSACTION|WORK))?$", re.IGNORECASE)

# Statements that would end (or nest) the runner's transaction. `ROLLBACK TO SAVEPOINT`
# does not end it and is deliberately not matched; `COMMIT PREPARED` / `PREPARE TRANSACTION`
# are, because they finish the current transaction too.
_TX_STATEMENT = re.compile(
    r"^(?:"
    r"BEGIN(?:\s+(?:TRANSACTION|WORK))?"
    r"|START\s+TRANSACTION"
    r"|(?:COMMIT|END|ROLLBACK|ABORT)(?:\s+(?:TRANSACTION|WORK))?"
    r"(?:\s+AND\s+(?:NO\s+)?CHAIN)?"
    r"|(?:COMMIT|ROLLBACK)\s+PREPARED\b.*"
    r"|PREPARE\s+TRANSACTION\b.*"
    r")$",
    re.IGNORECASE | re.DOTALL,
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
    """A migration contains a top-level statement that would end the runner's transaction."""

    def __init__(self, statement: str) -> None:
        super().__init__(statement)
        self.statement = statement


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


def _skip_single_quoted(sql: str, start: int) -> int:
    """Return the offset just past the closing quote of the string starting at `start`."""
    escape = _has_escape_prefix(sql, start)
    index, size = start + 1, len(sql)
    while index < size:
        char = sql[index]
        if escape and char == "\\":
            index += 2
            continue
        if char == "'":
            if index + 1 < size and sql[index + 1] == "'":
                index += 2
                continue
            return index + 1
        index += 1
    return size


def _has_escape_prefix(sql: str, quote: int) -> bool:
    """True for `E'...'` / `U&'...'`, where backslash escapes a character inside the string."""
    if quote == 0:
        return False
    prefix = sql[quote - 1]
    if prefix in "eE":
        before = sql[quote - 2] if quote >= 2 else ""
        return not (before.isalnum() or before == "_" or before == "$")
    return quote >= 2 and sql[quote - 2 : quote] in ("U&", "u&")


def _skip_double_quoted(sql: str, start: int) -> int:
    """Return the offset just past the closing quote of the identifier starting at `start`."""
    index, size = start + 1, len(sql)
    while index < size:
        if sql[index] == '"':
            if index + 1 < size and sql[index + 1] == '"':
                index += 2
                continue
            return index + 1
        index += 1
    return size


def _skip_line_comment(sql: str, start: int) -> int:
    newline = sql.find("\n", start + 2)
    return len(sql) if newline == -1 else newline + 1


def _skip_block_comment(sql: str, start: int) -> int:
    """Skip a (nested) block comment, as PostgreSQL allows."""
    depth, index, size = 1, start + 2, len(sql)
    while index < size and depth:
        if sql.startswith("/*", index):
            depth += 1
            index += 2
        elif sql.startswith("*/", index):
            depth -= 1
            index += 2
        else:
            index += 1
    return index


def _dollar_tag_end(sql: str, start: int) -> int | None:
    # PostgreSQL folds `$tag$` into the preceding identifier when there is no whitespace,
    # so only treat it as a dollar quote when it starts a token.
    if start > 0 and (sql[start - 1].isalnum() or sql[start - 1] in "_$"):
        return None
    match = _DOLLAR_TAG.match(sql, start)
    return match.end() if match else None


def _skip_dollar_quoted(sql: str, start: int, tag_end: int) -> int:
    tag = sql[start:tag_end]
    close = sql.find(tag, tag_end)
    return len(sql) if close == -1 else close + len(tag)


def _strip_comments(sql: str) -> str:
    """Remove comments while leaving quoted text (including dollar bodies) untouched."""
    pieces: list[str] = []
    index, size = 0, len(sql)
    while index < size:
        char = sql[index]
        if char == "'":
            end = _skip_single_quoted(sql, index)
            pieces.append(sql[index:end])
            index = end
        elif char == '"':
            end = _skip_double_quoted(sql, index)
            pieces.append(sql[index:end])
            index = end
        elif char == "-" and sql.startswith("--", index):
            index = _skip_line_comment(sql, index)
            pieces.append(" ")
        elif char == "/" and sql.startswith("/*", index):
            index = _skip_block_comment(sql, index)
            pieces.append(" ")
        elif char == "$" and (tag_end := _dollar_tag_end(sql, index)) is not None:
            end = _skip_dollar_quoted(sql, index, tag_end)
            pieces.append(sql[index:end])
            index = end
        else:
            pieces.append(char)
            index += 1
    return "".join(pieces)


def _normalize(segment: str) -> str:
    """Collapse a statement to its keywords for classification; empty for comments only."""
    text = _strip_comments(segment).strip()
    if text.endswith(";"):
        text = text[:-1].rstrip()
    return re.sub(r"\s+", " ", text)


@dataclass(frozen=True)
class _Statement:
    start: int
    end: int
    normalized: str


def _statements(sql: str) -> list[_Statement]:
    """Split `sql` on top-level semicolons, ignoring quoted text and comments."""
    statements: list[_Statement] = []
    start, index, size = 0, 0, len(sql)
    while index < size:
        char = sql[index]
        if char == "'":
            index = _skip_single_quoted(sql, index)
        elif char == '"':
            index = _skip_double_quoted(sql, index)
        elif char == "-" and sql.startswith("--", index):
            index = _skip_line_comment(sql, index)
        elif char == "/" and sql.startswith("/*", index):
            index = _skip_block_comment(sql, index)
        elif char == "$" and (tag_end := _dollar_tag_end(sql, index)) is not None:
            index = _skip_dollar_quoted(sql, index, tag_end)
        elif char == ";":
            normalized = _normalize(sql[start : index + 1])
            if normalized:
                statements.append(_Statement(start, index + 1, normalized))
            index += 1
            start = index
        else:
            index += 1
    normalized = _normalize(sql[start:size])
    if normalized:
        statements.append(_Statement(start, size, normalized))
    return statements


def strip_transaction_control(sql: str) -> str:
    """Drop a leading BEGIN and trailing COMMIT so the runner owns the transaction."""
    statements = _statements(sql)
    drop: set[int] = set()
    if statements and _WRAPPER_BEGIN.match(statements[0].normalized):
        drop.add(0)
    if len(statements) > 1 and _WRAPPER_COMMIT.match(statements[-1].normalized):
        drop.add(len(statements) - 1)
    if not drop:
        return sql

    pieces: list[str] = []
    cursor = 0
    for position, statement in enumerate(statements):
        if position in drop:
            pieces.append(sql[cursor : statement.start])
            cursor = statement.end
    pieces.append(sql[cursor:])
    return "".join(pieces)


def find_transaction_control(sql: str) -> str | None:
    """Return the first remaining top-level transaction-control statement, if any."""
    for statement in _statements(sql):
        if _TX_STATEMENT.match(statement.normalized):
            return statement.normalized
    return None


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
            leaked = find_transaction_control(sql)
            if leaked is not None:
                raise TransactionControlLeaked(leaked)
            with conn.transaction():
                conn.execute(sql)
                conn.execute(UPSERT, (migration.version, migration.checksum))
        except (OSError, UnicodeError) as exc:
            print(f"could not read {migration.path.name}: {type(exc).__name__}", file=sys.stderr)
            return 2
        except TransactionControlLeaked as exc:
            print(
                f"migration {migration.version} contains transaction control"
                f" ({exc.statement!r}); the runner owns the transaction",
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
