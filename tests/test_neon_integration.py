"""Integration tests for the Neon writer.

Skipped unless TEST_DATABASE_URL points at a THROWAWAY Postgres (for example a local container
in CI). Never point it at your Neon dev or production branch: the tests drop and recreate tables.
"""

from __future__ import annotations

import os
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

psycopg = pytest.importorskip("psycopg")
from psycopg.types.json import Jsonb  # noqa: E402

from jobscraper.publish import (  # noqa: E402
    COLUMNS,
    GuardError,
    PublishSettings,
    build_rows,
    check_guard,
)
from jobscraper.storage.neon import NeonError, NeonPublisher, StaleRunError  # noqa: E402
from tests.test_publish import make_row  # noqa: E402

DSN = os.environ.get("TEST_DATABASE_URL")
pytestmark = pytest.mark.skipif(not DSN, reason="TEST_DATABASE_URL not set")

MIGRATION = Path(__file__).resolve().parents[1] / "migrations" / "001_init.sql"
MIGRATION_PROFILE = Path(__file__).resolve().parents[1] / "migrations" / "003_profile.sql"
MIGRATION_CONSTRAINTS = (
    Path(__file__).resolve().parents[1] / "migrations" / "007_integrity_constraints.sql"
)
SETTINGS = PublishSettings()
RUN1 = datetime.now(UTC).replace(microsecond=0)


@pytest.fixture(autouse=True)
def fresh_schema():
    with psycopg.connect(DSN, autocommit=True) as conn:
        conn.execute("DROP TABLE IF EXISTS jobs, publish_meta, schema_migrations CASCADE")
        conn.execute(MIGRATION.read_text())
        conn.execute(MIGRATION_PROFILE.read_text())
        conn.execute(MIGRATION_CONSTRAINTS.read_text())
    yield


def rows(*ids: str, now: datetime, profile: str = "support"):
    sheet = [
        make_row(job_id=i, job_url=f"https://example.com/{i}", first_seen=now.isoformat())
        for i in ids
    ]
    return build_rows(sheet, SETTINGS, now, profile)


def count(profile: str = "support") -> int:
    with NeonPublisher(DSN) as pub:
        return pub.count_jobs(profile)


def test_publish_twice_is_idempotent():
    plan = rows("a", "b", "c", now=RUN1)
    with NeonPublisher(DSN) as pub:
        pub.replace_jobs(COLUMNS, plan.rows, profile="support", run_start=RUN1, sheet_rows=3)
    run2 = RUN1 + timedelta(hours=10)
    plan2 = rows("a", "b", "c", now=run2)
    with NeonPublisher(DSN) as pub:
        deleted = pub.replace_jobs(
            COLUMNS, plan2.rows, profile="support", run_start=run2, sheet_rows=3
        )
    assert count() == 3 and deleted == 0


def test_publish_state_matches_the_rows_just_written():
    plan = rows("a", "b", "c", now=RUN1)
    with NeonPublisher(DSN) as pub:
        pub.replace_jobs(
            COLUMNS, plan.rows, profile="support", run_start=RUN1, sheet_rows=len(plan.rows)
        )
    with NeonPublisher(DSN) as pub:
        state = pub.publish_state("support")
    assert state.live == state.recorded == len(plan.rows)


def test_removed_row_is_deleted_on_next_publish():
    with NeonPublisher(DSN) as pub:
        pub.replace_jobs(
            COLUMNS, rows("a", "b", now=RUN1).rows, profile="support", run_start=RUN1, sheet_rows=2
        )
    run2 = RUN1 + timedelta(hours=10)
    with NeonPublisher(DSN) as pub:
        deleted = pub.replace_jobs(
            COLUMNS, rows("a", now=run2).rows, profile="support", run_start=run2, sheet_rows=2
        )
    assert deleted == 1 and count() == 1


def test_failure_rolls_back_and_keeps_previous_rows():
    with NeonPublisher(DSN) as pub:
        pub.replace_jobs(
            COLUMNS, rows("a", "b", now=RUN1).rows, profile="support", run_start=RUN1, sheet_rows=2
        )
    run2 = RUN1 + timedelta(hours=10)
    bad = rows("c", now=run2).rows
    bad[0]["job_url"] = "not-a-url"  # violates the CHECK constraint mid-transaction
    with NeonPublisher(DSN) as pub, pytest.raises(NeonError):
        pub.replace_jobs(COLUMNS, bad, profile="support", run_start=run2, sheet_rows=1)
    with psycopg.connect(DSN) as conn:
        ids = sorted(r[0] for r in conn.execute("SELECT job_id FROM jobs"))
    assert ids == ["a", "b"]


def test_types_round_trip():
    with NeonPublisher(DSN) as pub:
        pub.replace_jobs(
            COLUMNS, rows("a", now=RUN1).rows, profile="support", run_start=RUN1, sheet_rows=1
        )
    with psycopg.connect(DSN) as conn:
        skills, score, version, hit = conn.execute(
            "SELECT skills_matched, match_score, scoring_version, "
            "search @@ plainto_tsquery('english','customer') FROM jobs"
        ).fetchone()
    assert skills == ["excel", "english"] and float(score) == 68.0 and version == 2 and hit


def _hold_profile_lock(profile: str, acquired: threading.Event, release: threading.Event) -> None:
    """Hold the transaction-scoped publish lock until the test releases it."""
    with psycopg.connect(DSN, autocommit=True) as conn:
        with conn.transaction():
            conn.execute("SELECT pg_advisory_xact_lock(hashtext(%s))", (profile,))
            acquired.set()
            assert release.wait(30), "the test never released the lock"


def _publish(profile: str, plan) -> None:
    with NeonPublisher(DSN) as pub:
        pub.replace_jobs(
            COLUMNS,
            plan.rows,
            profile=profile,
            run_start=RUN1,
            sheet_rows=len(plan.rows),
        )


def test_concurrent_publishes_for_different_profiles_do_not_block():
    plan = rows("a", now=RUN1, profile="research")
    acquired, release = threading.Event(), threading.Event()
    with ThreadPoolExecutor(max_workers=2) as pool:
        holder = pool.submit(_hold_profile_lock, "support", acquired, release)
        assert acquired.wait(30), "lock holder never acquired the lock"
        publisher = pool.submit(_publish, "research", plan)
        try:
            # The publish must finish while the other profile's lock is still held. If it
            # blocked, result() times out and the assertion below never runs.
            publisher.result(timeout=30)
        finally:
            release.set()
            holder.result(timeout=30)
    assert count("research") == len(plan.rows)


def test_concurrent_publishes_same_profile_serialize():
    plan = rows("a", "b", now=RUN1)
    acquired, release = threading.Event(), threading.Event()
    with ThreadPoolExecutor(max_workers=2) as pool:
        holder = pool.submit(_hold_profile_lock, "support", acquired, release)
        assert acquired.wait(30), "lock holder never acquired the lock"
        publisher = pool.submit(_publish, "support", plan)
        try:
            with pytest.raises(TimeoutError):
                publisher.result(timeout=1)
        finally:
            release.set()
            holder.result(timeout=30)
            publisher.result(timeout=30)
    assert count("support") == len(plan.rows)


def test_publish_baseline_counts_only_rows_a_healthy_read_could_publish():
    now = datetime.now(UTC).replace(microsecond=0)
    seed = rows("seed", now=now).rows[0]

    def variant(job_id: str, **changes):
        row = dict(seed)
        row["job_id"] = job_id
        row.update(changes)
        return row

    seeded = [
        variant("in"),
        variant("kept", first_seen=now - timedelta(days=90), application_status="Applied"),
        variant("aged", first_seen=now - timedelta(days=90), application_status="New"),
        variant(
            "expired",
            application_deadline=(now - timedelta(days=2)).date(),
        ),
        variant(
            "expired_kept",
            first_seen=now - timedelta(days=90),
            application_status="Applied",
            application_deadline=(now - timedelta(days=2)).date(),
        ),
    ]
    with NeonPublisher(DSN) as pub:
        pub.replace_jobs(COLUMNS, seeded, profile="support", run_start=now, sheet_rows=len(seeded))
        baseline = pub.publish_baseline("support", SETTINGS)

    assert baseline.live == 5
    # `aged` is outside the window, `expired`/`expired_kept` are past their deadline, and
    # the deadline rule drops a row even when its status is kept.
    assert baseline.expected == 2
    assert baseline.last_published == now


def test_an_older_run_is_refused_after_a_newer_publish_commits():
    run2 = RUN1 + timedelta(hours=10)
    with NeonPublisher(DSN) as pub:
        pub.replace_jobs(
            COLUMNS,
            rows("new", now=run2).rows,
            profile="support",
            run_start=run2,
            sheet_rows=1,
        )
    with NeonPublisher(DSN) as pub, pytest.raises(StaleRunError):
        pub.replace_jobs(
            COLUMNS,
            rows("old", now=RUN1).rows,
            profile="support",
            run_start=RUN1,
            sheet_rows=1,
        )
    with psycopg.connect(DSN) as conn:
        ids = [r[0] for r in conn.execute("SELECT job_id FROM jobs")]
    assert ids == ["new"]


# --- integrity constraints (007) -------------------------------------------------------


def _insert(job: dict) -> None:
    columns = ", ".join(COLUMNS)
    placeholders = ", ".join(f"%({column})s" for column in COLUMNS)
    values = {
        column: Jsonb(job[column]) if isinstance(job[column], dict) else job[column]
        for column in COLUMNS
    }
    with psycopg.connect(DSN) as conn:
        conn.execute(f"INSERT INTO jobs ({columns}) VALUES ({placeholders})", values)


def insert(job: dict) -> None:
    """Insert one built row directly, bypassing the publish path."""
    _insert(job)


def rejects(job: dict) -> None:
    with pytest.raises(psycopg.errors.CheckViolation):
        _insert(job)


@pytest.mark.parametrize("score", [-1, 101])
def test_score_out_of_range_is_rejected(score):
    job = rows("score", now=RUN1).rows[0]
    job["match_score"] = score
    rejects(job)


def test_score_100_and_null_are_accepted():
    high = rows("high", now=RUN1).rows[0]
    high["match_score"] = 100
    unscored = rows("unscored", now=RUN1).rows[0]
    unscored["match_score"] = None
    insert(high)
    insert(unscored)
    assert count() == 2


def test_unknown_status_is_rejected():
    job = rows("status", now=RUN1).rows[0]
    job["application_status"] = "new"
    rejects(job)


def test_documented_statuses_are_accepted():
    for status in ("New", "Saved", "Applied", "Interview", "Offer", "Rejected", "Ignored"):
        job = rows(f"status-{status}", now=RUN1).rows[0]
        job["application_status"] = status
        insert(job)
    assert count() == 7


def test_guard_refuses_an_empty_plan_over_a_healthy_copy():
    seeded = rows(*[f"job-{index}" for index in range(12)], now=RUN1)
    with NeonPublisher(DSN) as pub:
        pub.replace_jobs(
            COLUMNS, seeded.rows, profile="support", run_start=RUN1, sheet_rows=len(seeded.rows)
        )
        state = pub.publish_baseline("support", SETTINGS)

    empty = build_rows([], SETTINGS, RUN1, "support")
    with pytest.raises(GuardError):
        check_guard(len(empty.rows), expected=state.expected, live=state.live, settings=SETTINGS)
