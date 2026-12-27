"""Database health checks for the daily publish (Task 11, audit MON-01/MON-02).

What: after a publish, verify that every profile's `publish_meta` row is recent, that the
database has not grown past its storage budget, that the Neon branch count is not crowding
the plan cap, and that the billing period's compute and egress consumption are below the
Free-plan allowances. Problems are emitted as one JSON line so the workflow log is
machine-readable.
Inputs: `NEON_DATABASE_URL_PUBLISHER` (required); `NEON_API_KEY` and `NEON_PROJECT_ID`
(both optional together, but a partial pair is a configuration error).
Outputs one structured JSON line containing an overall severity, the backward-compatible
`problems` list, and separate warning/critical lists.
Failure behavior: warnings exit 0 by default (or 1 with `--fail-on-warning`); critical
findings exit 1; invalid configuration or an unavailable core database check exits 2.
Connection strings are never printed.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Mapping
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from urllib.parse import quote, urlparse

import psycopg

MB = 1024 * 1024
GB = 1_000_000_000  # Neon reports data_transfer_bytes in decimal GB.
NEON_API_BASE = "https://console.neon.tech/api/v2"
WARN_PCT = 70
CRITICAL_PCT = 90
API_ATTEMPTS = 3
_ALLOWED_SCHEMES = ("https",)


def _threshold_problem(
    current: float,
    cap: float,
    *,
    label: str,
    current_text: str,
    cap_text: str,
    warning_pct: int,
    critical_pct: int,
) -> str | None:
    """Return a threshold problem message, or None when under the warning line."""
    # Decimal string conversion prevents binary float rounding from hiding an exact
    # threshold boundary. The percentage is retained for display only.
    scaled_current = Decimal(str(current)) * 100
    scaled_cap = Decimal(str(cap))
    if scaled_current >= scaled_cap * critical_pct:
        pct = current / cap * 100
        return f"{label} critical: {current_text} of the {cap_text} cap ({pct:.0f}%)"
    if scaled_current >= scaled_cap * warning_pct:
        pct = current / cap * 100
        return f"{label} warning: {current_text} of the {cap_text} cap ({pct:.0f}%)"
    return None


def check(
    now: datetime,
    *,
    max_age_hours: int,
    storage_bytes: int,
    max_storage_mb: int,
    branch_count: int | None,
    max_branches: int,
    ages: Mapping[str, timedelta],
    cu_hours: float | None = None,
    max_cu_hours: int = 100,
    transfer_bytes: int | None = None,
    max_transfer_gb: int = 5,
    warning_pct: int = WARN_PCT,
    critical_pct: int = CRITICAL_PCT,
) -> list[str]:
    """Return every problem worth alerting on. Pure: no database, no clock, no environment."""
    problems: list[str] = []

    if not ages:
        problems.append("heartbeat missing: publish_meta has no rows")
    for profile in sorted(ages):
        age = ages[profile]
        if age > timedelta(hours=max_age_hours):
            hours = age.total_seconds() / 3600
            last = now - age
            problems.append(
                f"{profile} stale: last publish {hours:.1f}h ago "
                f"at {last:%Y-%m-%dT%H:%MZ} (limit {max_age_hours}h)"
            )

    storage_mb = storage_bytes / MB
    problem = _threshold_problem(
        storage_bytes,
        max_storage_mb * MB,
        label="storage",
        current_text=f"{storage_mb:.1f} MB",
        cap_text=f"{max_storage_mb} MB",
        warning_pct=warning_pct,
        critical_pct=critical_pct,
    )
    if problem is not None:
        problems.append(problem)

    if branch_count is not None:
        problem = _threshold_problem(
            branch_count,
            max_branches,
            label="branches",
            current_text=str(branch_count),
            cap_text=str(max_branches),
            warning_pct=warning_pct,
            critical_pct=critical_pct,
        )
        if problem is not None:
            problems.append(problem)

    # `compute_time_seconds` is CU-seconds weighted by compute size, so dividing by 3600
    # yields CU-hours directly. It resets each billing period, matching the Free allowance.
    if cu_hours is not None:
        problem = _threshold_problem(
            cu_hours,
            max_cu_hours,
            label="compute",
            current_text=f"{cu_hours:.1f}",
            cap_text=f"{max_cu_hours} CU-hour",
            warning_pct=warning_pct,
            critical_pct=critical_pct,
        )
        if problem is not None:
            problems.append(problem)

    if transfer_bytes is not None:
        egress_gb = transfer_bytes / GB
        problem = _threshold_problem(
            egress_gb,
            max_transfer_gb,
            label="egress",
            current_text=f"{egress_gb:.2f} GB",
            cap_text=f"{max_transfer_gb} GB",
            warning_pct=warning_pct,
            critical_pct=critical_pct,
        )
        if problem is not None:
            problems.append(problem)

    return problems


def _get_json(request: urllib.request.Request) -> object:
    """GET and decode JSON, retrying transient network and Neon rate/server errors."""
    scheme = urlparse(request.full_url).scheme
    if scheme not in _ALLOWED_SCHEMES:
        raise ValueError(f"unsupported URL scheme: {scheme!r}")
    for attempt in range(API_ATTEMPTS):
        try:
            with urllib.request.urlopen(request, timeout=20) as response:  # noqa: S310  # nosec B310 -- scheme validated against _ALLOWED_SCHEMES above
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            if exc.code not in (429, 500, 502, 503, 504) or attempt == API_ATTEMPTS - 1:
                raise
        except OSError:
            if attempt == API_ATTEMPTS - 1:
                raise
        time.sleep(2**attempt)
    raise AssertionError("unreachable")


def _read_database(dsn: str) -> tuple[dict[str, timedelta], int]:
    """Return each profile's publish age and the current database size in bytes."""
    with psycopg.connect(dsn, connect_timeout=15) as conn:
        rows = conn.execute("SELECT profile, now() - published_at FROM publish_meta").fetchall()
        size_row = conn.execute("SELECT pg_database_size(current_database())").fetchone()
    if size_row is None:
        raise ValueError("pg_database_size returned no row")
    return {str(profile): age for profile, age in rows}, int(size_row[0])


def _branch_count(api_key: str, project_id: str, api_base: str) -> int:
    """Count branches across every page of the Neon API v2 branch listing."""
    total = 0
    cursor: str | None = None
    for _ in range(100):
        url = f"{api_base.rstrip('/')}/projects/{project_id}/branches?limit=100"
        if cursor is not None:
            url = f"{url}&cursor={quote(cursor, safe='')}"
        request = urllib.request.Request(  # noqa: S310
            url,
            headers={"Authorization": f"Bearer {api_key}", "Accept": "application/json"},
        )
        payload = _get_json(request)
        if not isinstance(payload, dict):
            raise ValueError("unexpected branches payload")
        branches = payload.get("branches")
        if not isinstance(branches, list):
            raise ValueError("unexpected branches payload")
        total += len(branches)
        pagination = payload.get("pagination")
        next_cursor = pagination.get("next") if isinstance(pagination, dict) else None
        if not next_cursor:
            return total
        cursor = str(next_cursor)
    raise ValueError("branch pagination did not terminate")


def _project_usage(api_key: str, project_id: str, api_base: str) -> tuple[float, int]:
    """Return this billing period's CU-hours and egress bytes from the project object.

    `GET /projects/{id}` exposes `compute_time_seconds` (CU-seconds, weighted by compute
    size) and `data_transfer_bytes` on the Free plan, unlike the consumption-history
    endpoints, which require a paid plan. Both counters reset at the period boundary.
    """
    url = f"{api_base.rstrip('/')}/projects/{project_id}"
    request = urllib.request.Request(  # noqa: S310
        url,
        headers={"Authorization": f"Bearer {api_key}", "Accept": "application/json"},
    )
    payload = _get_json(request)
    if not isinstance(payload, dict):
        raise ValueError("unexpected project payload")
    project = payload.get("project")
    if not isinstance(project, dict):
        raise ValueError("unexpected project payload")
    seconds = project.get("compute_time_seconds")
    if not isinstance(seconds, (int, float)) or isinstance(seconds, bool):
        raise ValueError("project payload is missing compute_time_seconds")
    if "data_transfer_bytes" not in project:
        raise ValueError("project payload is missing data_transfer_bytes")
    transfer = project["data_transfer_bytes"]
    if not isinstance(transfer, (int, float)) or isinstance(transfer, bool):
        raise ValueError("project payload has a non-numeric data_transfer_bytes")
    return float(seconds) / 3600, int(transfer)


def _parse_args(argv: list[str] | None) -> argparse.Namespace | None:
    """Parse CLI args and validate limits. Returns None (and prints) on invalid input."""
    parser = argparse.ArgumentParser(
        description="Check Neon freshness, storage, branches, compute, and egress."
    )
    parser.add_argument("--max-age-hours", type=int, default=26)
    parser.add_argument("--max-branches", type=int, default=8)
    parser.add_argument("--max-storage-mb", type=int, default=700)
    parser.add_argument("--max-cu-hours", type=int, default=100)
    parser.add_argument("--max-transfer-gb", type=int, default=5)
    parser.add_argument("--warning-pct", type=int, default=WARN_PCT)
    parser.add_argument("--critical-pct", type=int, default=CRITICAL_PCT)
    parser.add_argument(
        "--fail-on-warning",
        action="store_true",
        help="exit non-zero for warnings (useful for strict deployment checks)",
    )
    args = parser.parse_args(argv)

    for flag, value in (
        ("--max-age-hours", args.max_age_hours),
        ("--max-branches", args.max_branches),
        ("--max-storage-mb", args.max_storage_mb),
        ("--max-cu-hours", args.max_cu_hours),
        ("--max-transfer-gb", args.max_transfer_gb),
    ):
        if value <= 0:
            print(f"{flag} must be positive", file=sys.stderr)
            return None

    if not 0 < args.warning_pct < args.critical_pct <= 100:
        print(
            "--warning-pct and --critical-pct must satisfy 0 < warning < critical <= 100",
            file=sys.stderr,
        )
        return None
    return args


def _fetch_api_readings(problems: list[str]) -> tuple[int | None, float | None, int | None, bool]:
    """Read Neon API branch count and usage.

    Returns `(branch_count, cu_hours, transfer_bytes, configuration_failed)`. A partial
    API-key pair counts as a configuration failure; a configured-but-failing check is
    recorded as a problem (an unchecked plan limit is a real problem, never a silent skip).
    """
    api_key = os.environ.get("NEON_API_KEY", "").strip()
    project_id = os.environ.get("NEON_PROJECT_ID", "").strip()
    configuration_failed = False
    if not api_key and not project_id:
        print("branch check skipped: NEON_API_KEY/NEON_PROJECT_ID not set", file=sys.stderr)
        print("usage check skipped: NEON_API_KEY/NEON_PROJECT_ID not set", file=sys.stderr)
        return None, None, None, False
    if not (api_key and project_id):
        print(
            "NEON_API_KEY and NEON_PROJECT_ID must either both be set or both be absent",
            file=sys.stderr,
        )
        problems.append("Neon API configuration incomplete")
        return None, None, None, True

    api_base = os.environ.get("NEON_API_BASE", "").strip() or NEON_API_BASE
    branch_count: int | None = None
    try:
        branch_count = _branch_count(api_key, project_id, api_base)
    except (OSError, ValueError) as exc:
        # Configured credentials that fail must not look like a clean branch check.
        print(f"branch check failed: {type(exc).__name__}", file=sys.stderr)
        problems.append(f"branch check failed: {type(exc).__name__}")

    cu_hours: float | None = None
    transfer_bytes: int | None = None
    try:
        cu_hours, transfer_bytes = _project_usage(api_key, project_id, api_base)
    except (OSError, ValueError) as exc:
        # Same reasoning as the branch check: an unchecked plan limit is a problem.
        print(f"usage check failed: {type(exc).__name__}", file=sys.stderr)
        problems.append(f"usage check failed: {type(exc).__name__}")
    return branch_count, cu_hours, transfer_bytes, configuration_failed


def _split_problems(problems: list[str]) -> tuple[list[str], list[str]]:
    """Separate warning problems from critical problems."""
    warnings: list[str] = []
    criticals: list[str] = []
    for problem in problems:
        if " warning:" in problem:
            warnings.append(problem)
        else:
            # Everything that is not a warning is a critical finding, including a
            # configured Neon API check that could not run.
            criticals.append(problem)
    return warnings, criticals


def _severity(criticals: list[str], warnings: list[str]) -> str:
    if criticals:
        return "critical"
    if warnings:
        return "warning"
    return "info"


def _exit_code(
    configuration_failed: bool,
    criticals: list[str],
    warnings: list[str],
    fail_on_warning: bool,
) -> int:
    if configuration_failed:
        return 2
    if criticals or (warnings and fail_on_warning):
        return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    if args is None:
        return 2
    dsn = os.environ.get("NEON_DATABASE_URL_PUBLISHER", "").strip()
    if not dsn:
        print("NEON_DATABASE_URL_PUBLISHER is not set", file=sys.stderr)
        return 2
    try:
        ages, storage_bytes = _read_database(dsn)
    except (psycopg.Error, OSError, ValueError) as exc:
        print(f"database health query failed: {type(exc).__name__}", file=sys.stderr)
        return 2

    problems: list[str] = []
    branch_count, cu_hours, transfer_bytes, configuration_failed = _fetch_api_readings(problems)
    problems.extend(
        check(
            datetime.now(UTC),
            max_age_hours=args.max_age_hours,
            storage_bytes=storage_bytes,
            max_storage_mb=args.max_storage_mb,
            branch_count=branch_count,
            max_branches=args.max_branches,
            ages=ages,
            cu_hours=cu_hours,
            max_cu_hours=args.max_cu_hours,
            transfer_bytes=transfer_bytes,
            max_transfer_gb=args.max_transfer_gb,
            warning_pct=args.warning_pct,
            critical_pct=args.critical_pct,
        )
    )
    warnings, criticals = _split_problems(problems)
    severity = _severity(criticals, warnings)
    cu_hours_out = None if cu_hours is None else round(cu_hours, 2)
    egress_gb_out = None if transfer_bytes is None else round(transfer_bytes / GB, 2)
    print(
        json.dumps(
            {
                "event": "db_health",
                "severity": severity,
                "heartbeat": "configured" if ages else "missing",
                "branch_count": branch_count,
                "max_branches": args.max_branches,
                "cu_hours": cu_hours_out,
                "egress_gb": egress_gb_out,
                "warnings": warnings,
                "criticals": criticals,
                "problems": problems,
            },
            sort_keys=True,
        )
    )
    return _exit_code(configuration_failed, criticals, warnings, args.fail_on_warning)


if __name__ == "__main__":
    raise SystemExit(main())
