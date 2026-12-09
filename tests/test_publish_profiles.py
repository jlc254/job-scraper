"""Publish is scoped per profile: one profile can never delete or block another (doc 15)."""

from __future__ import annotations

import json
import sys
import types
from datetime import UTC, datetime
from typing import NamedTuple

import pytest

from jobscraper.publish import COLUMNS, PublishSettings, build_rows
from jobscraper.publish_cli import EXIT_NEON, run_publish
from jobscraper.storage.neon import NeonError, NeonPublisher
from jobscraper.utils.errors import StorageError


def test_prune_profiles_refuses_an_empty_keep_list() -> None:
    publisher = NeonPublisher("postgresql://example.invalid/db")
    with pytest.raises(NeonError) as caught:
        publisher.prune_profiles([])
    assert "refusing to prune" in str(caught.value)


NOW = datetime(2026, 10, 16, 9, tzinfo=UTC)


def row(i: int) -> dict[str, str]:
    return {
        "job_id": f"j{i}",
        "title": "T",
        "company": "C",
        "job_url": f"https://x/{i}",
        "first_seen": "2026-10-15T08:00:00+00:00",
        "match_tier": "top",
        "match_score": "90",
    }


class FakeNeonError(RuntimeError):
    pass


class FakeStaleRunError(RuntimeError):
    pass


@pytest.fixture
def neon(monkeypatch):
    """A fake storage.neon so these tests need neither psycopg nor a database."""
    state: dict = {
        "rows": {},
        "expected": {},
        "pruned": None,
        "publish_state": {},
        "publish_state_error": set(),
        "stale": set(),
    }

    class Baseline(NamedTuple):
        live: int
        expected: int
        last_published: datetime | None

    class PublishState(NamedTuple):
        live: int
        recorded: int | None

    class Publisher:
        def __init__(self, dsn): ...
        def __enter__(self):
            return self

        def __exit__(self, *a): ...
        def count_jobs(self, profile):
            return len(state["rows"].get(profile, []))

        def _baseline(self, profile):
            live = len(state["rows"].get(profile, []))
            return Baseline(live, state["expected"].get(profile, live), None)

        def publish_baseline(self, profile, settings):
            # fw0j: the baseline must be read inside replace_jobs' locked transaction,
            # never before it, or two runs can pass the same stale count.
            raise AssertionError("publish_baseline read outside the publish lock")

        def replace_jobs(
            self, columns, rows, *, profile, run_start, sheet_rows, settings=None, guard=None
        ):
            if profile in state["stale"]:
                raise FakeStaleRunError("this run started before the last publish")
            if guard is not None:
                guard(self._baseline(profile))
            assert all(r["profile"] == profile for r in rows)
            state["rows"][profile] = [r["job_id"] for r in rows]
            return 0

        def publish_state(self, profile):
            if profile in state["publish_state_error"]:
                raise FakeNeonError("state read failed: OperationalError")
            override = state["publish_state"].get(profile)
            if override is not None:
                return PublishState(*override)
            live = len(state["rows"].get(profile, []))
            return PublishState(live, live)

        def prune_profiles(self, keep):
            state["pruned"] = list(keep)
            return 0

    module = types.ModuleType("jobscraper.storage.neon")
    module.NeonError, module.NeonPublisher = FakeNeonError, Publisher
    module.StaleRunError = FakeStaleRunError
    monkeypatch.setitem(sys.modules, "jobscraper.storage.neon", module)
    return state


def test_profile_is_first_column_and_written_on_every_row():
    plan = build_rows([row(1), row(2)], PublishSettings(), NOW, "community")
    assert COLUMNS[0] == "profile"
    assert {r["profile"] for r in plan.rows} == {"community"}


def test_same_job_id_in_two_profiles_stays_separate(neon):
    loaders = {"support": lambda: [row(1)], "community": lambda: [row(1)]}
    assert (
        run_publish(
            loaders=loaders, dsn="x", settings=PublishSettings(), now=NOW, out=lambda _: None
        )
        == 0
    )
    assert neon["rows"] == {"support": ["j1"], "community": ["j1"]}


def test_guard_uses_the_baseline_not_the_raw_live_count(neon):
    # The 2026-11-27 juliet replay: 95 live rows, 47 still inside the 30-day window,
    # 45 publishable. Comparing 45 against the raw 95 used to refuse this.
    neon["rows"]["support"] = [f"old{i}" for i in range(95)]
    neon["expected"]["support"] = 47
    code = run_publish(
        loaders={"support": lambda: [row(i) for i in range(45)]},
        dsn="x",
        settings=PublishSettings(),
        now=NOW,
        out=lambda _: None,
    )
    assert code == 0
    assert len(neon["rows"]["support"]) == 45


def test_guard_compares_publishable_rows_with_the_injected_baseline(neon):
    # The fake's publish_baseline raises if it is called outside replace_jobs, so this
    # also proves the CLI hands the guard the baseline it was given instead of re-reading.
    neon["rows"]["support"] = [f"old{i}" for i in range(95)]
    neon["expected"]["support"] = 47
    code = run_publish(
        loaders={"support": lambda: [row(i) for i in range(45)]},
        dsn="x",
        settings=PublishSettings(),
        now=NOW,
        out=lambda _: None,
    )
    assert code == 0
    assert len(neon["rows"]["support"]) == 45


def test_a_stale_run_skips_without_failing_or_overwriting(neon):
    neon["rows"]["support"] = [f"j{i}" for i in range(20)]
    neon["stale"].add("support")
    lines: list[str] = []
    code = run_publish(
        loaders={
            "support": lambda: [row(i) for i in range(12)],
            "community": lambda: [row(1)],
        },
        dsn="x",
        settings=PublishSettings(),
        now=NOW,
        out=lines.append,
    )
    assert code == 0
    assert any("Skipped stale run" in line for line in lines)
    # The newer publish that already committed is left untouched.
    assert len(neon["rows"]["support"]) == 20
    assert neon["rows"]["community"] == ["j1"]


def test_a_state_read_failure_does_not_abort_later_profiles(neon):
    neon["rows"]["support"] = [f"j{i}" for i in range(20)]
    neon["publish_state_error"].add("support")
    lines: list[str] = []
    code = run_publish(
        loaders={
            "support": lambda: [row(i) for i in range(12)],
            "community": lambda: [row(1)],
        },
        dsn="x",
        settings=PublishSettings(),
        now=NOW,
        out=lines.append,
    )
    assert code == EXIT_NEON
    assert neon["rows"]["community"] == ["j1"]
    assert any("state read failed" in line for line in lines)


def test_the_summary_line_is_bare_json(neon):
    lines: list[str] = []
    code = run_publish(
        loaders={"support": lambda: [row(1)]},
        dsn="x",
        settings=PublishSettings(),
        now=NOW,
        out=lines.append,
    )
    assert code == 0
    summaries = [json.loads(line) for line in lines if line.startswith("{")]
    assert summaries and summaries[0]["event"] == "publish"


def test_guard_still_blocks_a_collapse_inside_the_age_window(neon):
    neon["rows"]["support"] = [f"j{i}" for i in range(95)]
    neon["expected"]["support"] = 47
    code = run_publish(
        loaders={"support": lambda: [row(i) for i in range(10)]},
        dsn="x",
        settings=PublishSettings(),
        now=NOW,
        out=lambda _: None,
    )
    assert code == 6
    assert len(neon["rows"]["support"]) == 95  # untouched


def test_a_collapsed_profile_is_blocked_but_the_other_still_publishes(neon):
    neon["rows"]["community"] = [f"j{i}" for i in range(20)]
    loaders = {"support": lambda: [row(i) for i in range(12)], "community": lambda: []}
    code = run_publish(
        loaders=loaders, dsn="x", settings=PublishSettings(), now=NOW, out=lambda _: None
    )
    assert code == 6
    assert len(neon["rows"]["community"]) == 20  # untouched
    assert len(neon["rows"]["support"]) == 12


def test_post_publish_state_mismatch_fails_and_logs_summary(neon):
    neon["publish_state"]["support"] = (3, 2)
    lines: list[str] = []
    code = run_publish(
        loaders={"support": lambda: [row(1)]},
        dsn="x",
        settings=PublishSettings(),
        now=NOW,
        out=lines.append,
    )
    output = "\n".join(lines)
    assert code == EXIT_NEON
    assert '"ok": false' in output
    assert '"recorded": 2' in output


def test_unreadable_sheet_never_prunes(neon):
    def broken():
        raise RuntimeError("down")

    lines: list[str] = []
    code = run_publish(
        loaders={"support": lambda: [row(1)], "community": broken},
        dsn="x",
        settings=PublishSettings(),
        now=NOW,
        out=lines.append,
        prune_keep=["support", "community"],
    )
    assert code == 3 and neon["pruned"] is None
    output = "\n".join(lines)
    assert "RuntimeError" in output and "down" in output


def test_sheet_failure_shows_the_storage_cause(neon):
    def broken():
        raise StorageError(
            "read jobs failed: APIError (HTTP 429 RESOURCE_EXHAUSTED): quota exceeded"
        )

    lines: list[str] = []
    code = run_publish(
        loaders={"community": broken},
        dsn="x",
        settings=PublishSettings(),
        now=NOW,
        out=lines.append,
        prune_keep=["community"],
    )
    assert code == 3 and neon["pruned"] is None
    output = "\n".join(lines)
    assert "RESOURCE_EXHAUSTED" in output and "quota exceeded" in output


def test_partial_publish_never_prunes_but_full_publish_does(neon):
    run_publish(
        loaders={"community": lambda: [row(1)]},
        dsn="x",
        settings=PublishSettings(),
        now=NOW,
        out=lambda _: None,
    )
    assert neon["pruned"] is None
    run_publish(
        loaders={"support": lambda: [row(1)]},
        dsn="x",
        settings=PublishSettings(),
        now=NOW,
        out=lambda _: None,
        prune_keep=["support"],
    )
    assert neon["pruned"] == ["support"]
