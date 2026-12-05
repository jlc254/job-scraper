"""Argument-handling tests for scripts/schema_dump.sh (no database needed).

`schema_dump.sh` exits 2 for configuration errors and delegates real failures to
`pg_dump`. Every case here stops before the dump, so these tests run without Docker
or Postgres.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "schema_dump.sh"


def run(dsn: str | None = None, *, path: str = "/usr/bin:/bin") -> subprocess.CompletedProcess[str]:
    args = ["/bin/bash", str(SCRIPT)]
    if dsn is not None:
        args.append(dsn)
    return subprocess.run(
        args,
        capture_output=True,
        text=True,
        env={"PATH": path},
        check=False,
    )


def test_missing_argument_exits_2() -> None:
    result = run()

    assert result.returncode == 2
    assert "usage: schema_dump.sh" in result.stderr


def test_empty_argument_exits_2() -> None:
    result = run("")

    assert result.returncode == 2
    assert "usage: schema_dump.sh" in result.stderr


def test_pooled_host_is_refused() -> None:
    result = run("postgresql://user:secret@ep-x-123-pooler.eu.neon.tech/db")

    assert result.returncode == 2
    assert "refusing pooled DSN" in result.stderr


def test_pooler_in_the_password_does_not_trigger_the_refusal() -> None:
    # No docker on PATH, so the dump cannot run; that is fine. The point is that the
    # pooled guard classifies the host, not the whole DSN, and lets a direct host through.
    result = run("postgresql://user:se-pooler.cret@ep-direct.eu.neon.tech/db", path="/nonexistent")

    # Exit 2 would mean the argument/configuration guard fired for the wrong reason; the
    # script should instead fall through to the (missing) docker command.
    assert result.returncode != 2
    assert "refusing pooled DSN" not in result.stderr
