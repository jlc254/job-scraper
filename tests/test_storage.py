from __future__ import annotations

import re
from typing import Any

import pytest

from jobscraper.models import JobUpdate
from jobscraper.pipeline import dedupe_jobs, persist
from jobscraper.storage.google_sheets import GoogleSheetsStorage, col_letter
from jobscraper.storage.rows import JOBS_HEADERS, job_to_row
from jobscraper.storage.sqlite import SQLiteStorage
from jobscraper.utils.errors import StorageError
from jobscraper.utils.retry import DEFAULT_ATTEMPTS
from tests.helpers import T0, FakeAPIError, later, make_job


class FakeSpreadsheet:
    """Applies deleteDimension requests in order, like the real batchUpdate."""

    def __init__(self, sheet: FakeWorksheet) -> None:
        self.sheet = sheet
        self.calls = 0
        self.errors: list[Exception] = []
        self.other_requests: list[dict[str, Any]] = []  # formatting and freezing

    def batch_update(self, body: dict[str, Any]) -> None:
        self.calls += 1
        if self.errors:
            raise self.errors.pop(0)
        for request in body["requests"]:
            if "deleteDimension" not in request:
                self.other_requests.append(request)
                continue
            rng = request["deleteDimension"]["range"]
            assert rng["dimension"] == "ROWS" and rng["sheetId"] == self.sheet.id
            del self.sheet.values[rng["startIndex"] : rng["endIndex"]]


class FakeWorksheet:
    """In-memory stand-in for gspread.Worksheet."""

    id = 0

    def __init__(self, values: list[list[Any]] | None = None, title: str = "Sheet") -> None:
        self.values = values or []
        self.title = title
        self.fail_appends = 0
        self.read_errors: list[Exception] = []
        self.append_errors: list[Exception] = []
        self.update_errors: list[Exception] = []
        self.batch_errors: list[Exception] = []
        self.read_calls = 0
        self.row_values_calls = 0
        self.append_calls = 0
        self.update_calls = 0
        self.batch_calls = 0
        self.spreadsheet = FakeSpreadsheet(self)

    def row_values(self, index: int) -> list[Any]:
        self.row_values_calls += 1
        return list(self.values[index - 1]) if len(self.values) >= index else []

    def resize(self, rows: int | None = None, cols: int | None = None) -> None:
        if rows is not None:
            del self.values[rows:]
            while len(self.values) < rows:
                self.values.append([])
        if cols is not None:
            self.values = [row[:cols] for row in self.values]

    def get_all_values(self) -> list[list[Any]]:
        self.read_calls += 1
        if self.read_errors:
            raise self.read_errors.pop(0)
        return [list(r) for r in self.values]

    def update(self, *, range_name: str, values: list[list[Any]], **kw: Any) -> None:
        self.update_calls += 1
        if self.update_errors:
            raise self.update_errors.pop(0)
        if range_name == "A1":  # a full matrix from the top left corner
            while len(self.values) < len(values):
                self.values.append([])
            for index, row in enumerate(values):
                self.values[index] = list(row)
            return
        assert range_name.startswith("A1:")
        if not self.values:
            self.values = [[]]
        self.values[0] = list(values[0])

    def append_rows(self, values: list[list[Any]], **kw: Any) -> None:
        self.append_calls += 1
        if self.fail_appends:
            self.fail_appends -= 1
            raise RuntimeError("quota")
        if self.append_errors:
            raise self.append_errors.pop(0)
        self.values.extend([list(map(str, r)) for r in values])

    def batch_update(self, data: list[dict[str, Any]], **kw: Any) -> None:
        self.batch_calls += 1
        if self.batch_errors:
            raise self.batch_errors.pop(0)
        for item in data:
            m = re.fullmatch(r"([A-Z]+)(\d+)", item["range"])
            assert m, item["range"]
            col = 0
            for ch in m.group(1):
                col = col * 26 + ord(ch) - 64
            row = int(m.group(2)) - 1
            self.values[row][col - 1] = item["values"][0][0]


class FakeBook:
    """Stand-in for a gspread Spreadsheet: lists tabs and can add new ones."""

    def __init__(self) -> None:
        self.sheets: list[FakeWorksheet] = []
        self.worksheets_calls = 0
        self.worksheet_calls = 0

    def worksheets(self) -> list[FakeWorksheet]:
        self.worksheets_calls += 1
        return list(self.sheets)

    def worksheet(self, title: str) -> FakeWorksheet:
        self.worksheet_calls += 1
        for ws in self.sheets:
            if ws.title == title:
                return ws
        raise KeyError(title)

    def add_worksheet(self, title: str, rows: int, cols: int) -> FakeWorksheet:
        ws = FakeWorksheet(title=title)
        ws.id = len(self.sheets) + 1  # a distinct id per tab, so formatting requests can be checked
        self.sheets.append(ws)
        return ws


def test_col_letter() -> None:
    assert [col_letter(i) for i in (1, 26, 27, 52, 53)] == ["A", "Z", "AA", "AZ", "BA"]


def test_job_to_row_escapes_formulas_and_sets_status() -> None:
    row = job_to_row(make_job(title='=HYPERLINK("http://evil")', company="@x"))
    assert row["title"].startswith("'=") and row["company"].startswith("'@")
    assert row["application_status"] == "New"
    assert set(JOBS_HEADERS) >= set(row)


@pytest.fixture(params=["sqlite", "sheets"])
def storage(request):
    if request.param == "sqlite":
        return SQLiteStorage()
    return GoogleSheetsStorage(FakeWorksheet(), FakeWorksheet())


def user_cell_setter(storage):
    if isinstance(storage, SQLiteStorage):
        return lambda job_id, col, val: storage.set_user_cell(job_id, col, val)
    ws: FakeWorksheet = storage._jobs  # noqa: SLF001

    def setter(job_id, col, val):
        headers = ws.values[0]
        for row in ws.values[1:]:
            if row[headers.index("job_id")] == job_id:
                row[headers.index(col)] = val

    return setter


def read_cell(storage, job_id, col):
    if isinstance(storage, SQLiteStorage):
        return (storage.get_row(job_id) or {}).get(col)
    ws: FakeWorksheet = storage._jobs  # noqa: SLF001
    headers = ws.values[0]
    for row in ws.values[1:]:
        if row[headers.index("job_id")] == job_id:
            return row[headers.index(col)]
    return None


def test_rerun_is_idempotent_and_never_touches_user_columns(storage: Any, tmp_path: Any) -> None:
    job = make_job()
    out1 = dedupe_jobs([job], storage, T0, [])
    persist(storage, out1, tmp_path)
    assert len(out1.new_jobs) == 1

    user_cell_setter(storage)(job.job_id, "application_status", "Applied")
    user_cell_setter(storage)(job.job_id, "notes", "called them")

    other_source = make_job(
        job_id="zz", source="jobicy", source_job_id="j9", job_url="https://acme.com/c/9"
    )
    out2 = dedupe_jobs([job, other_source], storage, later(1), [])
    persist(storage, out2, tmp_path)
    assert out2.new_jobs == [] and len(out2.updates) == 1

    assert read_cell(storage, job.job_id, "application_status") == "Applied"
    assert read_cell(storage, job.job_id, "notes") == "called them"
    assert read_cell(storage, job.job_id, "last_seen").startswith("2026-10-02")
    assert read_cell(storage, job.job_id, "job_url") == "https://acme.com/c/9"
    assert len(storage.load_index()) == 1


def test_update_of_protected_column_is_refused(storage: Any) -> None:
    storage.append_jobs([make_job()])
    storage.load_index()
    for column in ("application_status", "notes", "title", "match_score"):
        with pytest.raises(StorageError):
            storage.update_jobs([JobUpdate(job_id="job-a", fields={column: "x"})])


def test_sheet_handles_reordered_and_extra_columns() -> None:
    ws = FakeWorksheet([["notes", "title", "my_custom", "job_id", "application_status"]])
    store = GoogleSheetsStorage(ws)
    store.append_jobs([make_job()])
    headers = ws.values[0]
    assert headers[:5] == ["notes", "title", "my_custom", "job_id", "application_status"]
    assert "match_score" in headers  # missing columns are appended, never reordered
    row = dict(zip(headers, ws.values[1], strict=False))
    assert row["title"] == "Customer Support Agent" and row["job_id"] == "job-a"
    assert row["notes"] == "" and row["my_custom"] == "" and row["application_status"] == "New"


def test_persist_retries_then_saves_locally(tmp_path: Any) -> None:
    ws = FakeWorksheet()
    ws.fail_appends = 2
    store = GoogleSheetsStorage(ws)
    out = dedupe_jobs([make_job()], store, T0, [])
    with pytest.raises(StorageError, match="saved to"):
        persist(store, out, tmp_path)
    assert list(tmp_path.glob("unsaved-*.json"))


def test_persist_recovers_after_one_failure(tmp_path: Any) -> None:
    ws = FakeWorksheet()
    ws.fail_appends = 1
    store = GoogleSheetsStorage(ws)
    out = dedupe_jobs([make_job()], store, T0, [])
    persist(store, out, tmp_path)
    assert len(ws.values) == 2 and not list(tmp_path.glob("unsaved-*.json"))


def test_read_failure_names_the_operation_and_status():
    ws = FakeWorksheet([["job_id"]])
    ws.read_errors = [FakeAPIError(500, "backend error", status="UNAVAILABLE")] * 4
    store = GoogleSheetsStorage(ws)
    with pytest.raises(StorageError, match=r"read jobs failed.*HTTP 500.*UNAVAILABLE"):
        store.load_index()


def test_read_is_retried_on_a_transient_error():
    ws = FakeWorksheet([["job_id"]])
    ws.read_errors = [FakeAPIError(503)]
    store = GoogleSheetsStorage(ws)
    assert store.load_index() == []
    assert ws.read_calls == 2


def test_read_does_not_retry_a_permission_error():
    ws = FakeWorksheet([["job_id"]])
    ws.read_errors = [FakeAPIError(403, "no access", status="PERMISSION_DENIED")]
    store = GoogleSheetsStorage(ws)
    with pytest.raises(StorageError, match="PERMISSION_DENIED"):
        store.load_index()
    assert ws.read_calls == 1


def test_appends_retry_429_then_succeed():
    ws = FakeWorksheet()
    ws.append_errors = [FakeAPIError(429), FakeAPIError(429)]
    store = GoogleSheetsStorage(ws)
    store.append_jobs([make_job()])
    assert ws.append_calls == 3


def test_appends_never_replay_a_5xx():
    ws = FakeWorksheet()
    ws.append_errors = [FakeAPIError(500)]
    store = GoogleSheetsStorage(ws)
    with pytest.raises(StorageError, match=r"append failed.*HTTP 500"):
        store.append_jobs([make_job()])
    assert ws.append_calls == 1


def test_update_is_retried_on_a_transient_error():
    ws = FakeWorksheet([["job_id", "salary"], ["job-a", ""]])
    ws.batch_errors = [FakeAPIError(503)]
    store = GoogleSheetsStorage(ws)
    store.update_jobs([JobUpdate(job_id="job-a", fields={"salary": "100k"})])
    assert ws.batch_calls == 2


def test_update_read_failures_use_a_single_retry_budget():
    ws = FakeWorksheet([["job_id", "salary"], ["job-a", ""]])
    ws.read_errors = [FakeAPIError(503)] * DEFAULT_ATTEMPTS
    store = GoogleSheetsStorage(ws)
    with pytest.raises(StorageError, match="HTTP 503"):
        store.update_jobs([JobUpdate(job_id="job-a", fields={"salary": "100k"})])
    assert ws.read_calls == DEFAULT_ATTEMPTS  # one read per outer attempt, not nested 4x4


def test_update_re_resolves_rows_when_a_retry_follows_a_reorder():
    ws = FakeWorksheet([["job_id", "salary"], ["job-a", ""], ["job-b", ""]])
    ws.batch_errors = [FakeAPIError(429)]
    original = ws.batch_update

    def batch_update(data, **kw):
        if ws.batch_errors:  # simulate a user sorting the tab during the retry wait
            ws.values[1], ws.values[2] = ws.values[2], ws.values[1]
        original(data, **kw)

    ws.batch_update = batch_update  # type: ignore[method-assign]
    store = GoogleSheetsStorage(ws)
    store.update_jobs([JobUpdate(job_id="job-a", fields={"salary": "100k"})])
    assert {r[0]: r[1] for r in ws.values[1:]} == {"job-a": "100k", "job-b": ""}
    assert ws.read_calls == 2  # a fresh read per attempt


def test_delete_retries_429_but_not_5xx():
    ws = FakeWorksheet([["job_id"], ["a"]])
    ws.spreadsheet.errors = [FakeAPIError(429)]
    store = GoogleSheetsStorage(ws)
    assert store.delete_rows("jobs", "job_id", {"a"}) == 1
    assert ws.spreadsheet.calls == 2

    ws2 = FakeWorksheet([["job_id"], ["a"]])
    ws2.spreadsheet.errors = [FakeAPIError(500)]
    store2 = GoogleSheetsStorage(ws2)
    with pytest.raises(StorageError, match=r"delete failed.*HTTP 500"):
        store2.delete_rows("jobs", "job_id", {"a"})
    assert ws2.spreadsheet.calls == 1


def test_delete_read_is_retried_on_a_transient_error():
    ws = FakeWorksheet([["job_id"], ["a"]])
    ws.read_errors = [FakeAPIError(503)]
    store = GoogleSheetsStorage(ws)
    assert store.delete_rows("jobs", "job_id", {"a"}) == 1
    assert ws.read_calls == 2 and ws.spreadsheet.calls == 1


def test_delete_read_failures_use_a_single_retry_budget():
    ws = FakeWorksheet([["job_id"], ["a"]])
    ws.read_errors = [FakeAPIError(503)] * DEFAULT_ATTEMPTS
    store = GoogleSheetsStorage(ws)
    with pytest.raises(StorageError, match="HTTP 503"):
        store.delete_rows("jobs", "job_id", {"a"})
    assert ws.read_calls == DEFAULT_ATTEMPTS
    assert ws.spreadsheet.calls == 0


def test_delete_re_resolves_rows_when_a_retry_follows_a_reorder():
    ws = FakeWorksheet([["job_id"], ["a"], ["b"]])
    ws.spreadsheet.errors = [FakeAPIError(429)]
    original = ws.spreadsheet.batch_update

    def batch_update(body):
        if ws.spreadsheet.errors:  # simulate a user sorting the tab during the retry wait
            ws.values[1], ws.values[2] = ws.values[2], ws.values[1]
        original(body)

    ws.spreadsheet.batch_update = batch_update  # type: ignore[method-assign]
    store = GoogleSheetsStorage(ws)
    assert store.delete_rows("jobs", "job_id", {"a"}) == 1
    assert [r[0] for r in ws.values[1:]] == ["b"]


def test_load_table_reads_the_header_from_get_all_values():
    ws = FakeWorksheet([["job_id", "title"], ["a", "b"]])
    store = GoogleSheetsStorage(ws)
    assert store.load_table("jobs") == [{"job_id": "a", "title": "b"}]
    assert ws.row_values_calls == 0


def test_from_env_lists_tabs_once_and_defers_the_header_read(monkeypatch):
    import base64
    import json
    import sys
    import types

    class FakeCredentials:
        @classmethod
        def from_service_account_info(cls, info, scopes):
            return object()

    service_account = types.ModuleType("google.oauth2.service_account")
    service_account.Credentials = FakeCredentials  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "google.oauth2.service_account", service_account)

    class OpenBook(FakeBook):
        def open_by_key(self, key):
            return self

    book = OpenBook()
    for title in ("Jobs", "Runs", "Excluded", "Health"):
        book.add_worksheet(title, 1000, 20)

    gspread = types.ModuleType("gspread")
    gspread.authorize = lambda creds: book  # type: ignore[attr-defined]
    gspread.WorksheetNotFound = type("WorksheetNotFound", (Exception,), {})  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "gspread", gspread)

    encoded = base64.b64encode(json.dumps({"type": "service_account"}).encode()).decode()
    environ = {
        "GOOGLE_SERVICE_ACCOUNT_JSON_B64": encoded,
        "GOOGLE_SHEET_ID_JULIET": "sheet-123",
    }

    store = GoogleSheetsStorage.from_env(environ)

    # One metadata read to resolve every tab, and no per-title lookup.
    assert book.worksheets_calls == 1
    assert book.worksheet_calls == 0
    # The header is not read until a write needs it.
    assert store._jobs.row_values_calls == 0  # noqa: SLF001

    store.append_jobs([make_job()])
    assert store._jobs.row_values_calls == 1  # noqa: SLF001
    assert store._jobs.values[0] == JOBS_HEADERS  # noqa: SLF001


def test_from_env_surfaces_the_inner_cause(monkeypatch):
    import base64
    import json
    import sys
    import types

    class FakeCredentials:
        @classmethod
        def from_service_account_info(cls, info, scopes):
            return object()

    service_account = types.ModuleType("google.oauth2.service_account")
    service_account.Credentials = FakeCredentials  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "google.oauth2.service_account", service_account)

    class FakeBook:
        def open_by_key(self, key):
            raise FakeAPIError(503, "backend unavailable", status="UNAVAILABLE")

    gspread = types.ModuleType("gspread")
    gspread.authorize = lambda creds: FakeBook()  # type: ignore[attr-defined]
    gspread.WorksheetNotFound = type("WorksheetNotFound", (Exception,), {})  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "gspread", gspread)

    encoded = base64.b64encode(json.dumps({"type": "service_account"}).encode()).decode()
    environ = {
        "GOOGLE_SERVICE_ACCOUNT_JSON_B64": encoded,
        "GOOGLE_SHEET_ID_JULIET": "sheet-123",
    }
    with pytest.raises(
        StorageError, match=r"could not open the Sheet.*HTTP 503.*UNAVAILABLE"
    ) as info:
        GoogleSheetsStorage.from_env(environ)
    assert encoded not in str(info.value)


def test_from_env_describes_a_permission_error_and_does_not_retry_it(monkeypatch):
    import base64
    import json
    import sys
    import types

    class FakeCredentials:
        @classmethod
        def from_service_account_info(cls, info, scopes):
            return object()

    service_account = types.ModuleType("google.oauth2.service_account")
    service_account.Credentials = FakeCredentials  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "google.oauth2.service_account", service_account)

    calls = 0

    class FakeBook:
        def open_by_key(self, key):
            nonlocal calls
            calls += 1
            raise PermissionError from FakeAPIError(
                403, "The caller does not have permission", status="PERMISSION_DENIED"
            )

    gspread = types.ModuleType("gspread")
    gspread.authorize = lambda creds: FakeBook()  # type: ignore[attr-defined]
    gspread.WorksheetNotFound = type("WorksheetNotFound", (Exception,), {})  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "gspread", gspread)

    encoded = base64.b64encode(json.dumps({"type": "service_account"}).encode()).decode()
    environ = {
        "GOOGLE_SERVICE_ACCOUNT_JSON_B64": encoded,
        "GOOGLE_SHEET_ID_JULIET": "sheet-123",
    }
    with pytest.raises(
        StorageError, match=r"could not open the Sheet.*HTTP 403.*PERMISSION_DENIED"
    ):
        GoogleSheetsStorage.from_env(environ)
    assert calls == 1  # a permanent 403 is not retried
