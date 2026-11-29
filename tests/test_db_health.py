"""Unit tests for scripts/db_health.py (Task 11).

`check()` is pure: ages are injected, so none of these open a database. `main()` is
exercised with its readers monkeypatched and a scrubbed environment, so it never reaches
Neon either.
"""

from __future__ import annotations

import importlib.util
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest

SPEC = importlib.util.spec_from_file_location(
    "db_health", Path(__file__).parent.parent / "scripts" / "db_health.py"
)
assert SPEC and SPEC.loader
db_health = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(db_health)

NOW = datetime(2026, 11, 29, 12, 0, tzinfo=UTC)
MB = 1024 * 1024
FRESH = {"juliet": timedelta(hours=2), "jumalaw98": timedelta(hours=1)}


def check(**overrides: Any) -> list[str]:
    values: dict[str, Any] = {
        "max_age_hours": 26,
        "storage_bytes": 10 * MB,
        "max_storage_mb": 700,
        "branch_count": 3,
        "max_branches": 8,
        "ages": FRESH,
    }
    values.update(overrides)
    return db_health.check(NOW, **values)


@pytest.fixture
def publisher_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("NEON_DATABASE_URL_PUBLISHER", "postgresql://example.invalid/db")
    monkeypatch.delenv("NEON_API_KEY", raising=False)
    monkeypatch.delenv("NEON_PROJECT_ID", raising=False)


def test_stale_profile_is_reported() -> None:
    problems = check(ages={"juliet": timedelta(hours=30), "jumalaw98": timedelta(hours=2)})
    assert any("juliet" in p and "stale" in p for p in problems)


def test_fresh_small_and_under_cap_is_clean() -> None:
    assert check() == []


def test_age_exactly_at_the_limit_is_not_stale() -> None:
    assert check(ages={"juliet": timedelta(hours=26)}) == []


def test_age_just_past_the_limit_is_stale() -> None:
    problems = check(ages={"juliet": timedelta(hours=26, minutes=1)})
    assert any("juliet" in p and "stale" in p for p in problems)


def test_missing_publish_meta_is_a_missing_heartbeat() -> None:
    problems = check(ages={})
    assert any("heartbeat" in p for p in problems)


def test_storage_stays_quiet_below_seventy_percent() -> None:
    assert check(storage_bytes=489 * MB) == []


def test_storage_warns_at_seventy_percent() -> None:
    problems = check(storage_bytes=490 * MB)
    assert any("storage" in p and "warning" in p and "70%" in p for p in problems)


def test_storage_is_critical_at_ninety_percent() -> None:
    problems = check(storage_bytes=630 * MB)
    assert any("storage" in p and "critical" in p for p in problems)
    assert not any("storage" in p and "warning" in p for p in problems)


def test_storage_over_the_cap_is_still_one_critical_problem() -> None:
    problems = check(storage_bytes=800 * MB)
    assert [p for p in problems if p.startswith("storage")] == [
        "storage critical: 800.0 MB of the 700 MB cap (114%)"
    ]


def test_branch_count_stays_quiet_below_seventy_percent() -> None:
    assert check(branch_count=5) == []


def test_branch_count_warns_at_seventy_percent() -> None:
    problems = check(branch_count=6)
    assert any("branches" in p and "warning" in p and "75%" in p for p in problems)


def test_branch_count_at_the_cap_is_critical() -> None:
    problems = check(branch_count=8)
    assert any("branches" in p and "critical" in p for p in problems)


def test_a_missing_branch_count_skips_that_check() -> None:
    assert check(branch_count=None) == []


def test_main_prints_one_json_line_and_exits_zero(
    publisher_env: None, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(
        db_health, "_read_database", lambda dsn: ({"juliet": timedelta(hours=2)}, 10 * MB)
    )
    assert db_health.main([]) == 0
    captured = capsys.readouterr()
    assert json.loads(captured.out) == {
        "event": "db_health",
        "heartbeat": "configured",
        "problems": [],
    }
    assert "branch check skipped" in captured.err


def test_main_exits_one_and_names_the_stale_profile(
    publisher_env: None, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(
        db_health, "_read_database", lambda dsn: ({"juliet": timedelta(hours=40)}, 10 * MB)
    )
    assert db_health.main([]) == 1
    payload = json.loads(capsys.readouterr().out)
    assert payload["event"] == "db_health"
    assert any("juliet" in p and "stale" in p for p in payload["problems"])


def test_main_reports_a_missing_heartbeat(
    publisher_env: None, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(db_health, "_read_database", lambda dsn: ({}, 10 * MB))
    assert db_health.main([]) == 1
    payload = json.loads(capsys.readouterr().out)
    assert payload["heartbeat"] == "missing"


def test_main_counts_branches_when_the_api_credentials_are_set(
    publisher_env: None, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("NEON_API_KEY", "key")
    monkeypatch.setenv("NEON_PROJECT_ID", "proj")
    monkeypatch.setattr(
        db_health, "_read_database", lambda dsn: ({"juliet": timedelta(hours=2)}, 10 * MB)
    )
    seen: dict[str, str] = {}

    def fake_branch_count(api_key: str, project_id: str, api_base: str) -> int:
        seen.update(api_key=api_key, project_id=project_id, api_base=api_base)
        return 9

    monkeypatch.setattr(db_health, "_branch_count", fake_branch_count)
    assert db_health.main([]) == 1
    payload = json.loads(capsys.readouterr().out)
    assert any("branches" in p for p in payload["problems"])
    assert seen["api_key"] == "key"
    assert seen["project_id"] == "proj"


def test_main_requires_the_publisher_dsn(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.delenv("NEON_DATABASE_URL_PUBLISHER", raising=False)
    assert db_health.main([]) == 2
    err = capsys.readouterr().err
    assert "NEON_DATABASE_URL_PUBLISHER" in err


def test_main_fails_loudly_when_the_query_fails(
    publisher_env: None, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def boom(dsn: str) -> tuple[dict[str, timedelta], int]:
        raise db_health.psycopg.OperationalError("server closed the connection")

    monkeypatch.setattr(db_health, "_read_database", boom)
    assert db_health.main([]) == 2
    err = capsys.readouterr().err
    assert "database health query failed" in err
    assert "postgresql://" not in err
