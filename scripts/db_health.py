"""Database health checks for the daily publish (Task 11, audit MON-01/MON-02).

What: after a publish, verify that every profile's `publish_meta` row is recent, that the
database has not grown past its storage budget, that the Neon branch count is not crowding
the plan cap, and that the billing period's compute and egress consumption are below the
Free-plan allowances. Problems are emitted as one JSON line so the workflow log is
machine-readable.
Inputs: `NEON_DATABASE_URL_PUBLISHER` (required), `NEON_API_KEY`/`NEON_PROJECT_ID`
(optional; the branch and usage checks are skipped with a notice when either is absent).
Outputs: `{"event": "db_health", "heartbeat": ..., "cu_hours": ..., "egress_gb": ...,
"problems": [...]}` on stdout.
Failure behavior: exit 0 when clean, 1 when any problem is reported (including a configured
branch or usage check that could not run), 2 when the core check itself could not run.
Connection strings are never printed.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
from collections.abc import Mapping
from datetime import UTC, datetime, timedelta
from urllib.parse import quote

import psycopg

MB = 1024 * 1024
GB = 1_000_000_000  # Neon reports data_transfer_bytes in decimal GB.
NEON_API_BASE = "https://console.neon.tech/api/v2"
WARN_PCT = 70
CRITICAL_PCT = 90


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

    storage_pct = storage_bytes / (max_storage_mb * MB) * 100
    storage_mb = storage_bytes / MB
    if storage_pct >= CRITICAL_PCT:
        problems.append(
            f"storage critical: {storage_mb:.1f} MB of the {max_storage_mb} MB cap "
            f"({storage_pct:.0f}%)"
        )
    elif storage_pct >= WARN_PCT:
        problems.append(
            f"storage warning: {storage_mb:.1f} MB of the {max_storage_mb} MB cap "
            f"({storage_pct:.0f}%)"
        )

    if branch_count is not None:
        branch_pct = branch_count / max_branches * 100
        if branch_pct >= CRITICAL_PCT:
            problems.append(
                f"branches critical: {branch_count} of the {max_branches} branch cap "
                f"({branch_pct:.0f}%)"
            )
        elif branch_pct >= WARN_PCT:
            problems.append(
                f"branches warning: {branch_count} of the {max_branches} branch cap "
                f"({branch_pct:.0f}%)"
            )

    # `compute_time_seconds` is CU-seconds weighted by compute size, so dividing by 3600
    # yields CU-hours directly. It resets each billing period, matching the Free allowance.
    if cu_hours is not None:
        compute_pct = cu_hours / max_cu_hours * 100
        if compute_pct >= CRITICAL_PCT:
            problems.append(
                f"compute critical: {cu_hours:.1f} of the {max_cu_hours} CU-hour cap "
                f"({compute_pct:.0f}%)"
            )
        elif compute_pct >= WARN_PCT:
            problems.append(
                f"compute warning: {cu_hours:.1f} of the {max_cu_hours} CU-hour cap "
                f"({compute_pct:.0f}%)"
            )

    if transfer_bytes is not None:
        egress_gb = transfer_bytes / GB
        egress_pct = egress_gb / max_transfer_gb * 100
        if egress_pct >= CRITICAL_PCT:
            problems.append(
                f"egress critical: {egress_gb:.2f} GB of the {max_transfer_gb} GB cap "
                f"({egress_pct:.0f}%)"
            )
        elif egress_pct >= WARN_PCT:
            problems.append(
                f"egress warning: {egress_gb:.2f} GB of the {max_transfer_gb} GB cap "
                f"({egress_pct:.0f}%)"
            )

    return problems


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
        request = urllib.request.Request(  # noqa: S310 - https base, never a file URL
            url,
            headers={"Authorization": f"Bearer {api_key}", "Accept": "application/json"},
        )
        with urllib.request.urlopen(request, timeout=20) as response:  # noqa: S310
            payload = json.loads(response.read().decode("utf-8"))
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
    request = urllib.request.Request(  # noqa: S310 - https base, never a file URL
        url,
        headers={"Authorization": f"Bearer {api_key}", "Accept": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=20) as response:  # noqa: S310
        payload = json.loads(response.read().decode("utf-8"))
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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Check Neon freshness, storage, branches, compute, and egress."
    )
    parser.add_argument("--max-age-hours", type=int, default=26)
    parser.add_argument("--max-branches", type=int, default=8)
    parser.add_argument("--max-storage-mb", type=int, default=700)
    parser.add_argument("--max-cu-hours", type=int, default=100)
    parser.add_argument("--max-transfer-gb", type=int, default=5)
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

    api_key = os.environ.get("NEON_API_KEY", "").strip()
    project_id = os.environ.get("NEON_PROJECT_ID", "").strip()
    branch_count: int | None = None
    cu_hours: float | None = None
    transfer_bytes: int | None = None
    problems: list[str] = []
    if api_key and project_id:
        api_base = os.environ.get("NEON_API_BASE", "").strip() or NEON_API_BASE
        try:
            branch_count = _branch_count(api_key, project_id, api_base)
        except (OSError, ValueError) as exc:
            # Configured credentials that fail must not look like a clean branch check:
            # an unchecked branch cap is a real problem, not a silent skip.
            print(f"branch check failed: {type(exc).__name__}", file=sys.stderr)
            problems.append(f"branch check failed: {type(exc).__name__}")
        try:
            cu_hours, transfer_bytes = _project_usage(api_key, project_id, api_base)
        except (OSError, ValueError) as exc:
            # Same reasoning as the branch check: an unchecked plan limit is a problem.
            print(f"usage check failed: {type(exc).__name__}", file=sys.stderr)
            problems.append(f"usage check failed: {type(exc).__name__}")
    else:
        print("branch check skipped: NEON_API_KEY/NEON_PROJECT_ID not set", file=sys.stderr)
        print("usage check skipped: NEON_API_KEY/NEON_PROJECT_ID not set", file=sys.stderr)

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
        )
    )
    print(
        json.dumps(
            {
                "event": "db_health",
                "heartbeat": "configured" if ages else "missing",
                "cu_hours": None if cu_hours is None else round(cu_hours, 2),
                "egress_gb": None if transfer_bytes is None else round(transfer_bytes / GB, 2),
                "problems": problems,
            },
            sort_keys=True,
        )
    )
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
