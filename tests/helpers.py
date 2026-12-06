from __future__ import annotations

import types
from datetime import UTC, datetime, timedelta
from typing import Any

from jobscraper.models import Job, WorkType
from jobscraper.parsers.normalize import normalize_job

T0 = datetime(2026, 10, 1, 3, 0, tzinfo=UTC)


class FakeAPIError(Exception):
    """Stand-in for gspread.exceptions.APIError (code, reason and headers)."""

    def __init__(
        self,
        code: int,
        message: str = "transient failure",
        status: str = "",
        retry_after: str | None = None,
        reason: str = "",
        response_status: int | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.error: dict[str, object] = {
            "code": code,
            "message": message,
            "status": status or f"S{code}",
        }
        if reason:
            self.error["errors"] = [{"reason": reason, "message": message}]
        self.response = types.SimpleNamespace(
            # gspread leaves code == -1 when the error body is not JSON, but the real
            # HTTP status is still on the response.
            status_code=response_status if response_status is not None else code,
            headers={"retry-after": retry_after} if retry_after is not None else {},
            text=message,
        )

    def __str__(self) -> str:
        return f"APIError: [{self.code}]: {self.error['message']}"


def make_job(**overrides: Any) -> Job:
    """A normalized Job with sensible defaults. Override any field."""
    base: dict[str, Any] = {
        "job_id": "job-a",
        "title": "Customer Support Agent",
        "company": "Acme Cloud Inc.",
        "job_url": "https://himalayas.app/jobs/acme-1",
        "source": "himalayas",
        "source_url": "https://himalayas.app/jobs",
        "source_job_id": "h-1",
        "location": "Worldwide",
        "work_type": WorkType.REMOTE,
        "description_excerpt": "Help customers with Zendesk and ticketing every day.",
        "first_seen": T0,
    }
    base.update(overrides)
    return normalize_job(Job(**base))


def later(days: float) -> datetime:
    return T0 + timedelta(days=days)
