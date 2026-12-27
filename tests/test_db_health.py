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
assert SPEC is not None
assert SPEC.loader is not None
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
        "cu_hours": None,
        "max_cu_hours": 100,
        "transfer_bytes": None,
        "max_transfer_gb": 5,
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


def test_storage_exactly_at_custom_warning_is_warning() -> None:
    # Exact boundary: 70 MB of a 100 MB cap with warning_pct=70 must warn.
    problems = check(
        max_storage_mb=100,
        storage_bytes=70 * MB,
        warning_pct=70,
        critical_pct=90,
    )
    assert any("storage warning" in p and "70%" in p for p in problems)


def test_storage_exactly_at_custom_critical_is_critical() -> None:
    # Exact boundary: 90 MB of a 100 MB cap with critical_pct=90 is critical,
    # not merely a warning.
    problems = check(
        max_storage_mb=100,
        storage_bytes=90 * MB,
        warning_pct=70,
        critical_pct=90,
    )
    assert any("storage critical" in p and "90%" in p for p in problems)
    assert not any("storage warning" in p for p in problems)


def test_storage_just_below_custom_warning_is_clean() -> None:
    assert (
        check(
            max_storage_mb=100,
            storage_bytes=69 * MB,
            warning_pct=70,
            critical_pct=90,
        )
        == []
    )


def test_branch_count_stays_quiet_below_seventy_percent() -> None:
    assert check(branch_count=5) == []


def test_branch_count_warns_at_seventy_percent() -> None:
    problems = check(branch_count=6)
    assert any("branches" in p and "warning" in p and "75%" in p for p in problems)


def test_branch_count_warning_does_not_fail_the_workflow_by_default(
    publisher_env: None, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("NEON_API_KEY", "key")
    monkeypatch.setenv("NEON_PROJECT_ID", "proj")
    monkeypatch.setattr(
        db_health, "_read_database", lambda dsn: ({"juliet": timedelta(hours=2)}, 10 * MB)
    )
    monkeypatch.setattr(db_health, "_branch_count", lambda *a: 6)
    monkeypatch.setattr(db_health, "_project_usage", lambda *a: (2.8, 10_000_000))

    assert db_health.main(["--max-branches", "8"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["severity"] == "warning"
    assert payload["branch_count"] == 6
    assert payload["max_branches"] == 8
    assert len(payload["warnings"]) == 1
    assert payload["criticals"] == []


def test_fail_on_warning_is_available_for_strict_checks(
    publisher_env: None, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("NEON_API_KEY", "key")
    monkeypatch.setenv("NEON_PROJECT_ID", "proj")
    monkeypatch.setattr(
        db_health, "_read_database", lambda dsn: ({"juliet": timedelta(hours=2)}, 10 * MB)
    )
    monkeypatch.setattr(db_health, "_branch_count", lambda *a: 6)
    monkeypatch.setattr(db_health, "_project_usage", lambda *a: (2.8, 10_000_000))

    assert db_health.main(["--max-branches", "8", "--fail-on-warning"]) == 1
    payload = json.loads(capsys.readouterr().out)
    assert payload["severity"] == "warning"


def test_branch_count_at_the_cap_is_critical() -> None:
    problems = check(branch_count=8)
    assert any("branches" in p and "critical" in p for p in problems)


def test_a_missing_branch_count_skips_that_check() -> None:
    assert check(branch_count=None) == []


def test_compute_stays_quiet_below_seventy_percent() -> None:
    assert check(cu_hours=69.9) == []


def test_compute_warns_at_seventy_percent() -> None:
    problems = check(cu_hours=70)
    assert any("compute" in p and "warning" in p and "70%" in p for p in problems)


def test_compute_warns_at_exact_fractional_warning_boundary() -> None:
    problems = check(cu_hours=18.9, max_cu_hours=27)
    assert any("compute" in p and "warning" in p and "70%" in p for p in problems)


def test_compute_is_critical_at_ninety_percent() -> None:
    problems = check(cu_hours=90)
    assert any("compute" in p and "critical" in p for p in problems)
    assert not any("compute" in p and "warning" in p for p in problems)


def test_compute_over_the_cap_is_still_one_critical_problem() -> None:
    problems = check(cu_hours=103.4)
    assert [p for p in problems if p.startswith("compute")] == [
        "compute critical: 103.4 of the 100 CU-hour cap (103%)"
    ]


def test_a_missing_compute_figure_skips_that_check() -> None:
    assert check(cu_hours=None) == []


DECIMAL_GB = 1_000_000_000


def test_egress_stays_quiet_below_seventy_percent() -> None:
    assert check(transfer_bytes=3_490_000_000) == []


def test_egress_warns_at_seventy_percent() -> None:
    problems = check(transfer_bytes=3_500_000_000)
    assert any("egress" in p and "warning" in p and "70%" in p for p in problems)


def test_egress_is_critical_at_ninety_percent() -> None:
    problems = check(transfer_bytes=4_500_000_000)
    assert any("egress" in p and "critical" in p for p in problems)


def test_a_missing_egress_figure_skips_that_check() -> None:
    assert check(transfer_bytes=None) == []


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
        "severity": "info",
        "heartbeat": "configured",
        "branch_count": None,
        "max_branches": 8,
        "cu_hours": None,
        "egress_gb": None,
        "warnings": [],
        "criticals": [],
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
    assert payload["severity"] == "critical"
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
    monkeypatch.setattr(db_health, "_project_usage", lambda *a: (1.0, 0))
    assert db_health.main([]) == 1
    payload = json.loads(capsys.readouterr().out)
    assert any("branches" in p for p in payload["problems"])
    assert seen["api_key"] == "key"
    assert seen["project_id"] == "proj"


def test_main_reports_usage_figures_and_passes_the_limits(
    publisher_env: None, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("NEON_API_KEY", "key")
    monkeypatch.setenv("NEON_PROJECT_ID", "proj")
    monkeypatch.setattr(
        db_health, "_read_database", lambda dsn: ({"juliet": timedelta(hours=2)}, 10 * MB)
    )
    monkeypatch.setattr(db_health, "_branch_count", lambda *a: 2)
    monkeypatch.setattr(db_health, "_project_usage", lambda *a: (74.0, 2_000_000_000))

    # 74 of the default 100 CU-hour cap is 74%: past the warning line, below critical.
    assert db_health.main([]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["cu_hours"] == 74.0
    assert payload["egress_gb"] == 2.0
    assert any("compute" in p and "warning" in p for p in payload["problems"])
    assert payload["severity"] == "warning"
    assert len(payload["warnings"]) == 1
    assert not any("egress" in p for p in payload["problems"])


def test_main_fails_when_a_configured_usage_check_fails(
    publisher_env: None, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("NEON_API_KEY", "key")
    monkeypatch.setenv("NEON_PROJECT_ID", "proj")
    monkeypatch.setattr(
        db_health, "_read_database", lambda dsn: ({"juliet": timedelta(hours=2)}, 10 * MB)
    )
    monkeypatch.setattr(db_health, "_branch_count", lambda *a: 2)

    def boom(*args: object) -> tuple[float, int]:
        raise ValueError("unexpected project payload")

    monkeypatch.setattr(db_health, "_project_usage", boom)
    assert db_health.main([]) == 1
    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert any("usage" in p for p in payload["problems"])
    assert "usage check failed" in captured.err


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
    dsn = "postgresql://secret-user:secret-pass@example.invalid/db"

    def boom(ignored: str) -> tuple[dict[str, timedelta], int]:
        # The message embeds the DSN so the assertion below can actually fail if main()
        # ever prints the exception text instead of only its type name.
        raise db_health.psycopg.OperationalError(f"could not connect to {dsn}")

    monkeypatch.setattr(db_health, "_read_database", boom)
    assert db_health.main([]) == 2
    err = capsys.readouterr().err
    assert "database health query failed" in err
    assert dsn not in err
    assert "secret-pass" not in err


@pytest.mark.parametrize(
    "flag",
    [
        "--max-age-hours",
        "--max-branches",
        "--max-storage-mb",
        "--max-cu-hours",
        "--max-transfer-gb",
    ],
)
def test_main_rejects_non_positive_limits(
    publisher_env: None, flag: str, capsys: pytest.CaptureFixture[str]
) -> None:
    assert db_health.main([flag, "0"]) == 2
    err = capsys.readouterr().err
    assert flag in err
    assert "positive" in err


def test_main_fails_when_a_configured_branch_check_fails(
    publisher_env: None, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("NEON_API_KEY", "key")
    monkeypatch.setenv("NEON_PROJECT_ID", "proj")
    monkeypatch.setattr(
        db_health, "_read_database", lambda dsn: ({"juliet": timedelta(hours=2)}, 10 * MB)
    )

    def boom(api_key: str, project_id: str, api_base: str) -> int:
        raise OSError("name resolution failed")

    monkeypatch.setattr(db_health, "_branch_count", boom)
    monkeypatch.setattr(db_health, "_project_usage", lambda *a: (1.0, 0))
    assert db_health.main([]) == 1
    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert any("branch" in p for p in payload["problems"])
    assert "branch check failed" in captured.err


def test_api_configuration_must_be_all_or_nothing(
    publisher_env: None, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("NEON_API_KEY", "key")
    monkeypatch.delenv("NEON_PROJECT_ID", raising=False)
    monkeypatch.setattr(
        db_health, "_read_database", lambda dsn: ({"juliet": timedelta(hours=2)}, 10 * MB)
    )
    assert db_health.main([]) == 2
    payload = json.loads(capsys.readouterr().out)
    assert payload["severity"] == "critical"
    assert "Neon API configuration incomplete" in payload["criticals"]


def test_warning_and_critical_thresholds_are_configurable(
    publisher_env: None,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setenv("NEON_API_KEY", "key")
    monkeypatch.setenv("NEON_PROJECT_ID", "proj")
    monkeypatch.setattr(
        db_health, "_read_database", lambda dsn: ({"juliet": timedelta(hours=2)}, 10 * MB)
    )
    monkeypatch.setattr(db_health, "_branch_count", lambda *a: 6)
    monkeypatch.setattr(db_health, "_project_usage", lambda *a: (2.8, 10_000_000))
    assert db_health.main(["--warning-pct", "76", "--critical-pct", "95"]) == 0
    assert json.loads(capsys.readouterr().out)["severity"] == "info"


def test_invalid_severity_thresholds_are_rejected(
    publisher_env: None, capsys: pytest.CaptureFixture[str]
) -> None:
    assert db_health.main(["--warning-pct", "90", "--critical-pct", "70"]) == 2
    captured = capsys.readouterr()
    assert "0 < warning < critical <= 100" in captured.err
    assert captured.out == ""


def test_project_usage_returns_cu_hours_and_egress_bytes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    urls: list[str] = []

    class Response:
        def read(self) -> bytes:
            return json.dumps(
                {
                    "project": {
                        "compute_time_seconds": 4686,
                        "data_transfer_bytes": 3985344,
                    }
                }
            ).encode()

        def __enter__(self) -> Response:
            return self

        def __exit__(self, *args: object) -> None:
            return None

    def fake_urlopen(request: Any, timeout: int) -> Response:
        urls.append(request.full_url)
        return Response()

    monkeypatch.setattr(db_health.urllib.request, "urlopen", fake_urlopen)
    cu_hours, transfer = db_health._project_usage("key", "proj", "https://api.test/v2/")
    assert urls == ["https://api.test/v2/projects/proj"]
    assert cu_hours == pytest.approx(1.3017, abs=1e-4)
    assert transfer == 3985344


def test_neon_get_retries_transient_network_errors(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls = 0

    class Response:
        def read(self) -> bytes:
            return b'{"project":{}}'

        def __enter__(self) -> Response:
            return self

        def __exit__(self, *args: object) -> None:
            return None

    def fake_urlopen(request: Any, timeout: int) -> Response:
        nonlocal calls
        calls += 1
        if calls == 1:
            raise db_health.urllib.error.URLError("temporary network issue")
        return Response()

    monkeypatch.setattr(db_health.urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setattr(db_health.time, "sleep", lambda seconds: None)
    payload = db_health._get_json(db_health.urllib.request.Request("https://api.test"))
    assert payload == {"project": {}}
    assert calls == 2


@pytest.mark.parametrize(
    "payload",
    [
        {},
        [],
        {"project": None},
        {"project": {"data_transfer_bytes": 0}},
        {"project": {"compute_time_seconds": 4686}},
        {"project": {"compute_time_seconds": "4686"}},
        {"project": {"compute_time_seconds": True}},
        {"project": {"compute_time_seconds": 4686, "data_transfer_bytes": "1 GB"}},
    ],
)
def test_project_usage_rejects_unusable_payloads(
    monkeypatch: pytest.MonkeyPatch, payload: dict[str, Any]
) -> None:
    class Response:
        def read(self) -> bytes:
            return json.dumps(payload).encode()

        def __enter__(self) -> Response:
            return self

        def __exit__(self, *args: object) -> None:
            return None

    monkeypatch.setattr(db_health.urllib.request, "urlopen", lambda request, timeout: Response())
    with pytest.raises(ValueError):
        db_health._project_usage("key", "proj", "https://api.test/v2")


def test_branch_pagination_cursor_is_url_encoded(monkeypatch: pytest.MonkeyPatch) -> None:
    urls: list[str] = []
    pages = [
        {"branches": [{"id": "a"}], "pagination": {"next": "a+b/c=="}},
        {"branches": [{"id": "b"}]},
    ]

    class Response:
        def __init__(self, payload: dict[str, Any]) -> None:
            self._payload = payload

        def read(self) -> bytes:
            return json.dumps(self._payload).encode()

        def __enter__(self) -> Response:
            return self

        def __exit__(self, *args: object) -> None:
            return None

    def fake_urlopen(request: Any, timeout: int) -> Response:
        urls.append(request.full_url)
        return Response(pages[len(urls) - 1])

    monkeypatch.setattr(db_health.urllib.request, "urlopen", fake_urlopen)
    assert db_health._branch_count("key", "proj", "https://api.test/v2") == 2
    assert "cursor=a%2Bb%2Fc%3D%3D" in urls[1]
