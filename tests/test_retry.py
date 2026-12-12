"""Retry/backoff for transient Sheets errors, plus a safe error description (doc 07)."""

from __future__ import annotations

import random

import pytest

from jobscraper.utils.errors import StorageError
from jobscraper.utils.retry import (
    DEFAULT_ATTEMPTS,
    MAX_DESCRIPTION_CHARS,
    MAX_RETRY_AFTER_S,
    MAX_TOTAL_SLEEP_S,
    QUOTA_DELAYS_S,
    RATE_LIMIT_ONLY,
    READ_MAX_TOTAL_SLEEP_S,
    RETRYABLE_STATUS,
    call_with_retry,
    describe_sheets_error,
    http_status,
    is_retryable,
)
from tests.helpers import FakeAPIError

PINNED_RETRYABLE = {429, 500, 502, 503, 504}


def test_a_permission_error_is_never_retried():
    # gspread raises a bare PermissionError for a permanent 403 on the open path.
    assert not is_retryable(PermissionError("no access"))


def test_description_follows_the_chained_api_error():
    cause = FakeAPIError(403, "The caller does not have permission", status="PERMISSION_DENIED")
    try:
        raise PermissionError from cause
    except PermissionError as exc:
        text = describe_sheets_error(exc)
    assert "HTTP 403" in text and "PERMISSION_DENIED" in text


def test_description_keeps_the_wrapper_operation_text():
    cause = FakeAPIError(503, "backend unavailable", status="UNAVAILABLE")
    try:
        try:
            raise cause
        except FakeAPIError as inner:
            raise StorageError("update failed") from inner
    except StorageError as exc:
        text = describe_sheets_error(exc)
    assert text.startswith("update failed")
    assert "HTTP 503" in text and "UNAVAILABLE" in text


def test_description_does_not_repeat_a_cause_it_already_contains():
    cause = FakeAPIError(503, "backend unavailable", status="UNAVAILABLE")
    try:
        try:
            raise cause
        except FakeAPIError as inner:
            raise StorageError(f"update failed: {describe_sheets_error(inner)}") from inner
    except StorageError as exc:
        text = describe_sheets_error(exc)
    assert text.startswith("update failed")
    assert text.count("HTTP 503") == 1


def test_http_status_prefers_a_real_response_status_over_the_fallback_code():
    # A non-JSON body makes gspread set code == -1; the response still knows it was a 503.
    exc = FakeAPIError(
        -1, "<html>Service Unavailable</html>", status="UNAVAILABLE", response_status=503
    )
    assert http_status(exc) == 503
    assert is_retryable(exc)
    assert "HTTP 503" in describe_sheets_error(exc)


def test_retryable_status_set_is_pinned():
    assert RETRYABLE_STATUS == PINNED_RETRYABLE


def test_only_transient_statuses_are_retryable():
    for status in PINNED_RETRYABLE:
        assert is_retryable(FakeAPIError(status))
    for status in (400, 401, 403, 404, 501):
        assert not is_retryable(FakeAPIError(status))


def test_transport_errors_are_retryable_but_programming_errors_are_not():
    assert is_retryable(ConnectionResetError("reset"))
    assert is_retryable(TimeoutError("slow"))
    assert not is_retryable(ValueError("nope"))


def test_permanent_local_os_errors_are_not_transport_failures():
    assert not is_retryable(FileNotFoundError("no such file"))
    assert not is_retryable(IsADirectoryError("expected a file"))


def test_google_auth_transport_errors_are_retryable():
    from google.auth.exceptions import TransportError

    assert is_retryable(TransportError("connection dropped"))
    assert not is_retryable(TransportError("connection dropped"), retry_transport=False)


def test_success_returns_without_sleeping():
    calls: list[int] = []
    sleeps: list[float] = []

    def op() -> str:
        calls.append(1)
        return "ok"

    assert call_with_retry("read", op, sleep=sleeps.append) == "ok"
    assert calls == [1]
    assert sleeps == []


def test_transient_failure_is_retried_then_succeeds():
    calls: list[int] = []
    sleeps: list[float] = []

    def op() -> str:
        calls.append(1)
        if len(calls) < 3:
            raise FakeAPIError(503)
        return "ok"

    assert call_with_retry("read", op, sleep=sleeps.append, rng=random.Random(0)) == "ok"
    assert len(calls) == 3
    assert len(sleeps) == 2


def test_permanent_failure_is_not_retried():
    calls: list[int] = []
    sleeps: list[float] = []

    def op() -> str:
        calls.append(1)
        raise FakeAPIError(403, "no access")

    with pytest.raises(FakeAPIError):
        call_with_retry("read", op, sleep=sleeps.append)
    assert calls == [1]
    assert sleeps == []


def test_gives_up_after_the_attempt_budget():
    calls: list[int] = []
    sleeps: list[float] = []

    def op() -> str:
        calls.append(1)
        raise FakeAPIError(500)

    with pytest.raises(FakeAPIError):
        call_with_retry("read", op, sleep=sleeps.append, rng=random.Random(0))
    assert len(calls) == DEFAULT_ATTEMPTS
    assert len(sleeps) == DEFAULT_ATTEMPTS - 1


def test_rate_limit_only_does_not_replay_a_5xx():
    calls: list[int] = []
    sleeps: list[float] = []

    def op() -> str:
        calls.append(1)
        raise FakeAPIError(500)

    with pytest.raises(FakeAPIError):
        call_with_retry("append", op, sleep=sleeps.append, retry_statuses=RATE_LIMIT_ONLY)
    assert calls == [1]
    assert sleeps == []


def test_transport_retry_can_be_disabled_for_non_idempotent_writes():
    calls: list[int] = []

    def op() -> str:
        calls.append(1)
        raise ConnectionResetError("reset")

    with pytest.raises(ConnectionResetError):
        call_with_retry("append", op, retry_transport=False, sleep=lambda _: None)
    assert calls == [1]


def test_rate_limit_only_retries_429():
    calls: list[int] = []
    sleeps: list[float] = []

    def op() -> str:
        calls.append(1)
        if len(calls) == 1:
            raise FakeAPIError(429)
        return "ok"

    assert (
        call_with_retry("append", op, sleep=sleeps.append, retry_statuses=RATE_LIMIT_ONLY) == "ok"
    )
    assert len(sleeps) == 1


def test_a_non_idempotent_write_only_replays_a_clean_429():
    class WriteFailed(Exception):
        non_idempotent = True

    def wrap(cause: BaseException) -> BaseException:
        try:
            raise cause
        except BaseException as exc:
            try:
                raise WriteFailed from exc
            except WriteFailed as wrapped:
                return wrapped

    assert is_retryable(wrap(FakeAPIError(429)))
    assert not is_retryable(wrap(FakeAPIError(500)))
    assert not is_retryable(wrap(ConnectionResetError("reset")))


def test_an_exhausted_inner_retry_is_not_retried_again():
    # A nested read has already spent its budget; the outer call must not restart it.
    try:
        raise FakeAPIError(429)
    except FakeAPIError as inner:
        try:
            raise StorageError("read jobs failed") from inner
        except StorageError as wrapped:
            assert not is_retryable(wrapped)


def test_a_wrapped_storage_error_does_not_restart_the_outer_budget():
    calls: list[int] = []

    def op() -> None:
        calls.append(1)
        try:
            raise FakeAPIError(429)
        except FakeAPIError as inner:
            raise StorageError("read jobs failed") from inner

    with pytest.raises(StorageError):
        call_with_retry("update", op, sleep=lambda _: None)
    assert calls == [1]


def test_retry_after_is_honoured_and_capped():
    calls: list[int] = []
    sleeps: list[float] = []

    def op() -> str:
        calls.append(1)
        if len(calls) == 1:
            raise FakeAPIError(429, retry_after="120")
        return "ok"

    assert call_with_retry("read", op, sleep=sleeps.append) == "ok"
    assert sleeps == [MAX_RETRY_AFTER_S]


def test_retry_after_is_read_through_a_wrapped_cause():
    calls: list[int] = []
    sleeps: list[float] = []

    def op() -> str:
        calls.append(1)
        if len(calls) == 1:
            try:
                raise FakeAPIError(429, retry_after="30")
            except FakeAPIError as cause:
                raise RuntimeError("wrapped") from cause
        return "ok"

    assert call_with_retry("read", op, sleep=sleeps.append) == "ok"
    assert sleeps == [30.0]


def test_total_sleep_is_capped():
    sleeps: list[float] = []

    def op() -> str:
        raise FakeAPIError(500)

    with pytest.raises(FakeAPIError):
        call_with_retry("read", op, attempts=10, sleep=sleeps.append, rng=random.Random(0))
    assert sum(sleeps) <= MAX_TOTAL_SLEEP_S
    assert len(sleeps) < 9


def test_a_quota_429_waits_for_the_per_minute_window():
    calls: list[int] = []
    sleeps: list[float] = []

    def op() -> str:
        calls.append(1)
        if len(calls) == 1:
            raise FakeAPIError(
                429,
                "Quota exceeded for quota metric 'Read requests'",
                status="RESOURCE_EXHAUSTED",
            )
        return "ok"

    assert call_with_retry("read", op, sleep=sleeps.append, rng=random.Random(0)) == "ok"
    assert len(sleeps) == 1
    assert sleeps[0] >= QUOTA_DELAYS_S[0]


def test_a_quota_429_still_honours_retry_after():
    calls: list[int] = []
    sleeps: list[float] = []

    def op() -> str:
        calls.append(1)
        if len(calls) == 1:
            raise FakeAPIError(
                429,
                "Quota exceeded",
                status="RESOURCE_EXHAUSTED",
                retry_after="20",
            )
        return "ok"

    assert call_with_retry("read", op, sleep=sleeps.append) == "ok"
    assert sleeps == [20.0]


def test_a_generic_429_keeps_the_short_backoff():
    calls: list[int] = []
    sleeps: list[float] = []

    def op() -> str:
        calls.append(1)
        if len(calls) == 1:
            raise FakeAPIError(429)
        return "ok"

    assert call_with_retry("read", op, sleep=sleeps.append, rng=random.Random(0)) == "ok"
    assert sleeps[0] < QUOTA_DELAYS_S[0]


def test_a_read_budget_outlasts_one_quota_window():
    calls: list[int] = []
    sleeps: list[float] = []

    def op() -> str:
        calls.append(1)
        if len(calls) < 4:
            raise FakeAPIError(429, "Quota exceeded", status="RESOURCE_EXHAUSTED")
        return "ok"

    assert (
        call_with_retry(
            "read",
            op,
            sleep=sleeps.append,
            rng=random.Random(0),
            max_total_sleep=READ_MAX_TOTAL_SLEEP_S,
        )
        == "ok"
    )
    assert len(sleeps) == 3
    assert sum(sleeps) > MAX_TOTAL_SLEEP_S


def test_the_default_budget_still_bounds_quota_waits():
    calls: list[int] = []
    sleeps: list[float] = []

    def op() -> str:
        calls.append(1)
        raise FakeAPIError(429, "Quota exceeded", status="RESOURCE_EXHAUSTED")

    with pytest.raises(FakeAPIError):
        call_with_retry("read", op, sleep=sleeps.append, rng=random.Random(0))
    assert sum(sleeps) <= MAX_TOTAL_SLEEP_S
    assert len(sleeps) < DEFAULT_ATTEMPTS


def test_description_names_status_reason_and_message():
    exc = FakeAPIError(429, "Quota exceeded for quota metric", status="RESOURCE_EXHAUSTED")
    text = describe_sheets_error(exc)
    assert "429" in text
    assert "RESOURCE_EXHAUSTED" in text
    assert "Quota exceeded" in text


def test_description_includes_the_nested_google_reason():
    exc = FakeAPIError(
        429, "Quota exceeded", status="RESOURCE_EXHAUSTED", reason="rateLimitExceeded"
    )
    text = describe_sheets_error(exc)
    assert "RESOURCE_EXHAUSTED" in text and "rateLimitExceeded" in text


def test_retry_warning_names_the_cause(caplog: pytest.LogCaptureFixture):
    def op() -> None:
        raise FakeAPIError(503, "backend unavailable")

    with caplog.at_level("WARNING"), pytest.raises(FakeAPIError):
        call_with_retry("read", op, attempts=2, sleep=lambda _: None)
    assert "HTTP 503" in caplog.text and "backend unavailable" in caplog.text


def test_description_is_short_and_redacts_credential_material():
    secret = "ya29." + "a" * 80
    exc = FakeAPIError(
        500,
        f"UNAVAILABLE https://sheets.googleapis.com/v4/x?key={secret}&token=abc " + "x" * 500,
        status="UNAVAILABLE",
    )
    text = describe_sheets_error(exc)
    assert len(text) <= MAX_DESCRIPTION_CHARS
    assert secret not in text
    assert "[redacted]" in text


def test_description_redacts_a_bot_token():
    token = "123456789:" + "A" * 40
    text = describe_sheets_error(FakeAPIError(500, f"failed with {token}"))
    assert token not in text
