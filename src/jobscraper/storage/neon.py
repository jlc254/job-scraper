"""Write-only Neon copy (doc 13, doc 15). Not a full Storage implementation.

What: opens one connection with the publisher role and replaces ONE PROFILE's slice of the
jobs copy in one transaction. Every read, upsert, delete and meta row is scoped by profile,
so publishing one person's jobs can never remove or change another person's rows.
Inputs: the DIRECT connection string (never logged), column names, typed row dicts.
Outputs: count of stale rows deleted.
Failure behavior: any database error becomes NeonError with no connection string or SQL text.
The transaction rolls back, so the dashboard keeps showing the previous data.
"""

from __future__ import annotations

import time
from collections.abc import Callable, Mapping, Sequence
from datetime import datetime
from types import TracebackType
from typing import TYPE_CHECKING, Any, NamedTuple

if TYPE_CHECKING:
    from jobscraper.publish import PublishSettings

import psycopg
from psycopg import sql
from psycopg.types.json import Jsonb

# Explicit casts keep empty lists and NULLs unambiguous for Postgres.
_CASTS: dict[str, str] = {
    "skills_matched": "text[]",
    "skills_missing": "text[]",
    "match_breakdown": "jsonb",
}

# `expected` mirrors `build_rows`: a row counts only if it is inside the age window (or kept
# by status) AND its deadline has not passed in Africa/Nairobi, which is the timezone
# `build_rows` uses for "today". Expired deadlines are dropped before the status rule there,
# so a kept-status row with a past deadline cannot be published either.
_BASELINE_SQL = """
    SELECT count(*),
           count(*) FILTER (
               WHERE (first_seen >= now() - make_interval(days => %s)
                      OR lower(application_status) = ANY(%s))
                 AND (application_deadline IS NULL
                      OR application_deadline >= (now() AT TIME ZONE 'Africa/Nairobi')::date)
           ),
           (SELECT max(published_at) FROM publish_meta WHERE profile = %s)
    FROM jobs WHERE profile = %s
"""


class NeonError(RuntimeError):
    """A Neon connection or write failed. The message never contains secrets."""


class StaleRunError(RuntimeError):
    """A publish whose `run_start` predates the last committed publish for its profile.

    Two runs for the same profile can overlap (a slow run plus its successor). The later
    run must not overwrite the newer data it never saw, so the older run skips instead.
    """


class PublishBaseline(NamedTuple):
    """What the guard needs to know before replacing a profile's rows.

    `live` is every row Neon holds for the profile. `expected` is how many of those a healthy
    Sheet read could still produce today: inside the age window, or carrying a kept status.
    """

    live: int
    expected: int
    last_published: datetime | None


class PublishState(NamedTuple):
    """What Neon holds for a profile after a publish attempt.

    `recorded` is None when the profile has no publish_meta row.
    """

    live: int
    recorded: int | None


def _safe(exc: Exception) -> str:
    code = getattr(exc, "sqlstate", None)
    return f"{type(exc).__name__}" + (f" (SQLSTATE {code})" if code else "")


def _adapt(value: Any) -> Any:
    return Jsonb(value) if isinstance(value, dict) else value


class NeonPublisher:
    def __init__(self, dsn: str, *, retries: int = 1, backoff_seconds: float = 3.0) -> None:
        self._dsn = dsn
        self._retries = retries
        self._backoff = backoff_seconds
        self._conn: psycopg.Connection[Any] | None = None

    def __enter__(self) -> NeonPublisher:
        self._conn = self._connect()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None

    def _connect(self) -> psycopg.Connection[Any]:
        """Connect with one retry: compute may be waking from scale-to-zero."""
        last: Exception | None = None
        for attempt in range(self._retries + 1):
            try:
                return psycopg.connect(self._dsn, connect_timeout=15, autocommit=True)
            except psycopg.Error as exc:
                last = exc
                if attempt < self._retries:
                    time.sleep(self._backoff)
        raise NeonError(f"could not connect to Neon: {_safe(last or RuntimeError())}") from None

    def _require(self) -> psycopg.Connection[Any]:
        if self._conn is None:
            raise NeonError("publisher used outside a with-block")
        return self._conn

    def count_jobs(self, profile: str) -> int:
        """Rows currently held for this profile only (used by the collapse guard)."""
        try:
            row = (
                self._require()
                .execute("SELECT count(*) FROM jobs WHERE profile = %s", (profile,))
                .fetchone()
            )
        except psycopg.Error as exc:
            raise NeonError(f"count failed: {_safe(exc)}") from None
        return int(row[0]) if row else 0

    def publish_baseline(self, profile: str, settings: PublishSettings) -> PublishBaseline:
        """One round trip: live rows, rows a healthy read could produce today, last publish.

        The guard used to compare against the raw live count, which turns any idle period into a
        false collapse: the window keeps ageing rows out while nothing is publishing. Counting
        the rows still inside the window (or kept by status) gives a time-adjusted baseline.
        """
        try:
            return self._baseline_from(self._require(), profile, settings)
        except psycopg.Error as exc:
            raise NeonError(f"baseline read failed: {_safe(exc)}") from None

    @staticmethod
    def _baseline_from(
        execute: psycopg.Connection[Any] | psycopg.Cursor[Any],
        profile: str,
        settings: PublishSettings,
    ) -> PublishBaseline:
        """Read the guard baseline through an existing connection or cursor.

        `replace_jobs` calls this inside its locked transaction so the count cannot move
        between the guard decision and the replacement.
        """
        keep = [s.casefold() for s in settings.keep_statuses]
        row = execute.execute(
            _BASELINE_SQL, (settings.max_age_days, keep, profile, profile)
        ).fetchone()
        if row is None:
            return PublishBaseline(0, 0, None)
        return PublishBaseline(int(row[0]), int(row[1]), row[2])

    def publish_state(self, profile: str) -> PublishState:
        """Read back live rows and the recorded count in one round trip."""
        try:
            row = (
                self._require()
                .execute(
                    "SELECT (SELECT count(*) FROM jobs WHERE profile = %s), "
                    "(SELECT job_count FROM publish_meta WHERE profile = %s)",
                    (profile, profile),
                )
                .fetchone()
            )
        except psycopg.Error as exc:
            raise NeonError(f"state read failed: {_safe(exc)}") from None
        if row is None:
            return PublishState(0, None)
        return PublishState(int(row[0]), int(row[1]) if row[1] is not None else None)

    def prune_profiles(self, keep: Sequence[str]) -> int:
        """Delete rows and meta of profiles that are no longer enabled (doc 15, D33).

        Refuses an empty `keep`, so a config mistake can never wipe the whole table.
        """
        if not keep:
            raise NeonError("refusing to prune with no enabled profiles")
        conn = self._require()
        try:
            with conn.transaction():
                with conn.cursor() as cur:
                    cur.execute("DELETE FROM jobs WHERE profile <> ALL(%s)", (list(keep),))
                    removed = cur.rowcount
                    cur.execute("DELETE FROM publish_meta WHERE profile <> ALL(%s)", (list(keep),))
        except psycopg.Error as exc:
            raise NeonError(f"prune failed and was rolled back: {_safe(exc)}") from None
        return max(removed, 0)

    def replace_jobs(
        self,
        columns: Sequence[str],
        rows: Sequence[Mapping[str, Any]],
        *,
        profile: str,
        run_start: datetime,
        sheet_rows: int,
        batch_size: int = 200,
        settings: PublishSettings | None = None,
        guard: Callable[[PublishBaseline], None] | None = None,
    ) -> int:
        """Upsert this profile's rows, delete its rows not refreshed this run, update its meta.

        Everything happens in one transaction. Every row must carry the same `profile`.
        Every value is a bound parameter and column names are composed as identifiers.
        `run_start` must equal `published_at` on the rows.

        Two publishes for the same profile serialize; different profiles do not block.
        The lock releases on commit or rollback. When `guard` is given, the baseline is read
        and the guard runs *after* the lock is held, so two concurrent runs cannot both pass
        against the same stale count. Raising from `guard` rolls the transaction back.
        """
        if guard is not None and settings is None:
            raise NeonError("a guard requires publish settings")
        cols = sql.SQL(", ").join(sql.Identifier(c) for c in columns)
        values = sql.SQL(", ").join(
            sql.SQL("%s::" + _CASTS[c]) if c in _CASTS else sql.SQL("%s") for c in columns
        )
        updates = sql.SQL(", ").join(
            sql.SQL("{c} = EXCLUDED.{c}").format(c=sql.Identifier(c))
            for c in columns
            if c not in ("profile", "job_id")
        )
        upsert = sql.SQL(
            "INSERT INTO jobs ({cols}) VALUES ({values}) "
            "ON CONFLICT (profile, job_id) DO UPDATE SET {updates}"
        ).format(cols=cols, values=values, updates=updates)

        if "profile" not in columns or any(r["profile"] != profile for r in rows):
            raise NeonError("every row must carry the profile being published")
        conn = self._require()
        try:
            with conn.transaction():
                with conn.cursor() as cur:
                    cur.execute("SELECT pg_advisory_xact_lock(hashtext(%s))", (profile,))
                    row = cur.execute(
                        "SELECT published_at FROM publish_meta WHERE profile = %s", (profile,)
                    ).fetchone()
                    if row is not None and row[0] is not None and run_start < row[0]:
                        raise StaleRunError(
                            f"this run started at {run_start.isoformat()}, before the last "
                            f"publish at {row[0].isoformat()}; skipping so it cannot overwrite "
                            "newer data"
                        )
                    if guard is not None and settings is not None:
                        guard(self._baseline_from(cur, profile, settings))
                    for start in range(0, len(rows), batch_size):
                        batch = rows[start : start + batch_size]
                        cur.executemany(
                            upsert, [tuple(_adapt(r[c]) for c in columns) for r in batch]
                        )
                    cur.execute(
                        "DELETE FROM jobs WHERE profile = %s AND published_at < %s",
                        (profile, run_start),
                    )
                    deleted = cur.rowcount
                    cur.execute(
                        "INSERT INTO publish_meta (profile, published_at, job_count, sheet_rows) "
                        "VALUES (%s, %s, %s, %s) "
                        "ON CONFLICT (profile) DO UPDATE SET published_at = EXCLUDED.published_at, "
                        "job_count = EXCLUDED.job_count, sheet_rows = EXCLUDED.sheet_rows",
                        (profile, run_start, len(rows), sheet_rows),
                    )
        except psycopg.Error as exc:
            raise NeonError(f"publish failed and was rolled back: {_safe(exc)}") from None
        return max(deleted, 0)
