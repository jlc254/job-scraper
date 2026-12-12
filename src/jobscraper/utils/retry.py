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
# A per-minute quota window needs a wait measured in tens of seconds, not 2/4/8 s.
QUOTA_DELAYS_S = (30.0, 45.0, 60.0)
# Reads are idempotent, so they may spend more wall clock than a write retry.
READ_MAX_TOTAL_SLEEP_S = 180.0
MAX_DESCRIPTION_CHARS = 300
RETRYABLE_STATUS = frozenset({429, 500, 502, 503, 504})
RATE_LIMIT_ONLY = frozenset({429})

_REDACT = RedactionFilter()
# Indirection so tests can neutralize the real wall-clock backoff.
_sleep: Callable[[float], None] = time.sleep


def http_status(exc: BaseException) -> int | None:
    """HTTP status carried by a gspread/google-api error, if any.

    gspread leaves ``code == -1`` when the error body is not JSON, but the real HTTP
    status is still on the response, so a non-positive code is not authoritative.
    """
    code = getattr(exc, "code", None)
    if isinstance(code, int) and code > 0:
        return code
    status = getattr(getattr(exc, "response", None), "status_code", None)
    if isinstance(status, int) and status > 0:
        return status
    return None


# Local filesystem errors are OSError subclasses but permanent: never replay them.
_PERMANENT_OS_ERRORS = (
    PermissionError,
    FileNotFoundError,
    FileExistsError,
    IsADirectoryError,
    NotADirectoryError,
)


def _is_transport_error(exc: BaseException) -> bool:
    """A dropped connection, regardless of which layer wrapped it."""
    if isinstance(exc, _PERMANENT_OS_ERRORS):
        return False
    # requests wraps connection and timeout failures in IOError (OSError) subclasses.
    if isinstance(exc, OSError):
        return True
    try:
        from google.auth.exceptions import TransportError
    except ImportError:  # pragma: no cover - google-auth is a Sheets dependency
        return False
    return isinstance(exc, TransportError)


def _cause(exc: BaseException) -> BaseException | None:
    cause = exc.__cause__
    return cause if cause is not None and cause is not exc else None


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
    # gspread raises a bare PermissionError (itself an OSError) for a permanent 403.
    if isinstance(exc, PermissionError):
        return False
    # A StorageError already carries our operation context; retrying it would restart
    # a budget that an inner call has already spent.
    from jobscraper.utils.errors import StorageError

    if isinstance(exc, StorageError):
        return False
    status = http_status(exc)
    cause = _cause(exc)
    if status is None and cause is not None:
        # A wrapper may hide the APIError that carries the real status.
        status = http_status(cause)
    non_idempotent = bool(getattr(exc, "non_idempotent", False))
    if not non_idempotent and cause is not None:
        non_idempotent = bool(getattr(cause, "non_idempotent", False))
    if status is not None:
        if non_idempotent and status != 429:
            return False
        return status in retry_statuses
    if non_idempotent:
        return False
    return retry_transport and _is_transport_error(exc)


def _retry_after(exc: BaseException) -> float | None:
    headers = getattr(getattr(exc, "response", None), "headers", None)
    value = headers.get("retry-after") if isinstance(headers, Mapping) else None
    if value is None:
        cause = _cause(exc)
        if cause is not None:
            return _retry_after(cause)
        return None
    try:
        return min(max(float(value), 0.0), MAX_RETRY_AFTER_S)
    except (TypeError, ValueError):
        cause = _cause(exc)
        return _retry_after(cause) if cause is not None else None


_QUOTA_SIGNATURES = frozenset(
    {"resource_exhausted", "ratelimitexceeded", "userratelimitexceeded", "quotaexceeded"}
)


def _is_quota_exhausted(exc: BaseException) -> bool:
    """Whether a 429 is a quota/rate window rather than a short-lived throttle."""
    status = http_status(exc)
    cause = _cause(exc)
    if status is None and cause is not None:
        status = http_status(cause)
    if status != 429:
        return False
    tokens = _error_reasons(getattr(exc, "error", None))
    if cause is not None:
        tokens += _error_reasons(getattr(cause, "error", None))
    if {token.casefold().replace(" ", "_") for token in tokens} & _QUOTA_SIGNATURES:
        return True
    message = str(exc).casefold()
    if cause is not None:
        message = f"{message} {cause}".casefold()
    return "quota" in message or "resource exhausted" in message


def _delay(attempt: int, exc: BaseException, rng: random.Random) -> float:
    hinted = _retry_after(exc)
    if hinted is not None:
        return hinted
    if _is_quota_exhausted(exc):
        index = min(attempt - 1, len(QUOTA_DELAYS_S) - 1)
        return QUOTA_DELAYS_S[index] + rng.uniform(0.0, 1.0)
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
    max_total_sleep: float = MAX_TOTAL_SLEEP_S,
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
            if slept + delay > max_total_sleep:
                raise
            log.warning(
                "retrying %s after a transient failure: %s",
                operation,
                describe_sheets_error(exc),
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


def _error_reasons(error: object) -> list[str]:
    """The status and nested ``error.errors[].reason`` values Google returns."""
    if not isinstance(error, Mapping):
        return []
    found: list[str] = []
    status = error.get("status")
    if isinstance(status, str) and status:
        found.append(status)
    entries = error.get("errors")
    if isinstance(entries, list):
        for entry in entries:
            reason = entry.get("reason") if isinstance(entry, Mapping) else None
            if isinstance(reason, str) and reason and reason not in found:
                found.append(reason)
    return found


def describe_sheets_error(exc: BaseException) -> str:
    """One short, redacted line naming the status, reason and message of a Sheets error."""
    status = http_status(exc)
    reasons = _error_reasons(getattr(exc, "error", None))
    if status is None and not reasons:
        # gspread wraps a permanent 403 in a bare PermissionError; the detail is the cause.
        cause = _cause(exc)
        if cause is not None:
            cause_desc = describe_sheets_error(cause)
            body = _clip(str(exc), MAX_DESCRIPTION_CHARS)
            if not body:
                return _clip(f"{type(exc).__name__} from {cause_desc}", MAX_DESCRIPTION_CHARS)
            if cause_desc in body or body in cause_desc:
                return body
            cause_status = http_status(cause)
            cause_reasons = _error_reasons(getattr(cause, "error", None))
            if (cause_status is not None and f"HTTP {cause_status}" in body) or any(
                reason in body for reason in cause_reasons
            ):
                return body
            return _clip(f"{body}: {cause_desc}", MAX_DESCRIPTION_CHARS)
    parts = [f"HTTP {status}"] if status is not None else []
    parts.extend(reasons)
    tag = type(exc).__name__
    if parts:
        tag = f"{tag} ({_clip(' '.join(parts), 120)})"
    head = f"{tag}: "
    body = _clip(str(exc), MAX_DESCRIPTION_CHARS - len(head))
    return head + body if body else tag
