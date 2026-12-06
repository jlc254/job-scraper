"""Retry with backoff for transient Google Sheets API failures (doc 07).

Only idempotent calls may be replayed on 5xx. Writes that can have applied before the
response was lost (`append_rows`, `delete_rows`) pass ``retry_statuses=RATE_LIMIT_ONLY``
so a 429 is retried but a 5xx is surfaced immediately instead of duplicating rows.

`describe_sheets_error` exists because the JSON log formatter only records the exception
type. The cause has to travel in the StorageError message for it to reach the CI log.
"""

from __future__ import annotations

import logging
import random
import time
from collections.abc import Callable, Mapping

from jobscraper.utils.logging import RedactionFilter

log = logging.getLogger(__name__)

DEFAULT_ATTEMPTS = 4
BASE_DELAY_S = 2.0
MAX_RETRY_AFTER_S = 60.0
MAX_TOTAL_SLEEP_S = 90.0
MAX_DESCRIPTION_CHARS = 300
RETRYABLE_STATUS = frozenset({429, 500, 502, 503, 504})
RATE_LIMIT_ONLY = frozenset({429})

_REDACT = RedactionFilter()
# Indirection so tests can neutralize the real wall-clock backoff.
_sleep: Callable[[float], None] = time.sleep


def http_status(exc: BaseException) -> int | None:
    """HTTP status carried by a gspread/google-api error, if any."""
    code = getattr(exc, "code", None)
    if isinstance(code, int):
        return code
    status = getattr(getattr(exc, "response", None), "status_code", None)
    return status if isinstance(status, int) else None


def is_retryable(
    exc: BaseException,
    *,
    retry_statuses: frozenset[int] = RETRYABLE_STATUS,
    retry_transport: bool = True,
) -> bool:
    """Whether this failure is transient. Permanent auth/permission errors never are.

    Set ``retry_transport=False`` for non-idempotent writes: a dropped connection may mean
    the write already landed, so replaying it could duplicate rows.
    """
    status = http_status(exc)
    if status is not None:
        return status in retry_statuses
    # requests wraps connection and timeout failures in IOError (OSError) subclasses.
    return retry_transport and isinstance(exc, OSError)


def _retry_after(exc: BaseException) -> float | None:
    headers = getattr(getattr(exc, "response", None), "headers", None)
    if not isinstance(headers, Mapping):
        return None
    value = headers.get("retry-after")
    if value is None:
        return None
    try:
        return min(max(float(value), 0.0), MAX_RETRY_AFTER_S)
    except (TypeError, ValueError):
        return None


def _delay(attempt: int, exc: BaseException, rng: random.Random) -> float:
    hinted = _retry_after(exc)
    if hinted is not None:
        return hinted
    return float(BASE_DELAY_S * 2 ** (attempt - 1) + rng.uniform(0.0, 1.0))


def call_with_retry[T](
    operation: str,
    func: Callable[[], T],
    *,
    attempts: int = DEFAULT_ATTEMPTS,
    retry_statuses: frozenset[int] = RETRYABLE_STATUS,
    retry_transport: bool = True,
    sleep: Callable[[float], None] | None = None,
    rng: random.Random | None = None,
) -> T:
    """Call `func`, retrying transient failures with exponential backoff plus jitter.

    Honors a ``Retry-After`` hint (capped) and a total-sleep budget. Re-raises the last
    failure once the budget is spent, so the caller can add the operation context.
    """
    generator = rng or random.Random()
    do_sleep = sleep or _sleep
    slept = 0.0
    for attempt in range(1, attempts + 1):
        try:
            return func()
        except Exception as exc:
            if attempt >= attempts or not is_retryable(
                exc, retry_statuses=retry_statuses, retry_transport=retry_transport
            ):
                raise
            delay = _delay(attempt, exc, generator)
            if slept + delay > MAX_TOTAL_SLEEP_S:
                raise
            log.warning(
                "retrying %s after a transient failure",
                operation,
                extra={"ctx": {"attempt": attempt, "delay_s": round(delay, 2)}},
            )
            do_sleep(delay)
            slept += delay
    raise AssertionError("unreachable")


def _clip(text: str, limit: int) -> str:
    text = _REDACT.redact(" ".join(text.split()))
    if len(text) > limit:
        text = text[: max(limit - 1, 0)] + "…"
    return text


def describe_sheets_error(exc: BaseException) -> str:
    """One short, redacted line naming the status, reason and message of a Sheets error."""
    status = http_status(exc)
    reason = ""
    error = getattr(exc, "error", None)
    if isinstance(error, Mapping):
        candidate = error.get("status")
        if isinstance(candidate, str):
            reason = candidate
    tag = type(exc).__name__
    details = " ".join(
        part for part in (f"HTTP {status}" if status is not None else "", reason) if part
    )
    if details:
        tag = f"{tag} ({details})"
    head = f"{tag}: "
    body = _clip(str(exc), MAX_DESCRIPTION_CHARS - len(head))
    return head + body if body else tag
