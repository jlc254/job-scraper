"""Google Sheets backend (D3). Columns are addressed by header name, never position.

The worksheets are injected so tests can use a fake. `from_env` builds the real
ones from a service account that has Editor access to the one Sheet and no
project roles (doc 08).
"""

from __future__ import annotations

import base64
import json
import logging
from collections.abc import Callable
from typing import Any, Protocol, cast

from jobscraper.models import ExcludedRecord, Job, JobUpdate, SourceRun, StoredJob
from jobscraper.models.dashboard import DashboardTable, sheet_value
from jobscraper.storage.base import Storage
from jobscraper.storage.rows import (
    EXCLUDED_HEADERS,
    HEALTH_HEADERS,
    JOBS_HEADERS,
    RUNS_HEADERS,
    excluded_to_row,
    job_to_row,
    row_to_stored,
    source_run_to_row,
    validate_update,
)
from jobscraper.utils.cells import safe_cell
from jobscraper.utils.errors import StorageError
from jobscraper.utils.retry import (
    MAX_TOTAL_SLEEP_S,
    RATE_LIMIT_ONLY,
    READ_MAX_TOTAL_SLEEP_S,
    RETRYABLE_STATUS,
    call_with_retry,
    describe_sheets_error,
)

log = logging.getLogger(__name__)
SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]


def _run[T](
    operation: str,
    func: Callable[[], T],
    *,
    retry_statuses: frozenset[int] = RETRYABLE_STATUS,
    retry_transport: bool = True,
    max_total_sleep: float = MAX_TOTAL_SLEEP_S,
) -> T:
    """Retry transient failures, then raise a StorageError that names the real cause.

    The JSON log formatter records only the exception type, so the status and reason
    have to travel in the message or the CI log stays uninformative.
    """
    try:
        return call_with_retry(
            operation,
            func,
            retry_statuses=retry_statuses,
            retry_transport=retry_transport,
            max_total_sleep=max_total_sleep,
        )
    except StorageError:
        raise
    except Exception as exc:  # noqa: BLE001 - third-party errors vary
        raise StorageError(f"{operation} failed: {describe_sheets_error(exc)}") from exc


class Worksheet(Protocol):
    """The slice of gspread.Worksheet this module uses."""

    def get_all_values(self) -> list[list[str]]: ...
    def row_values(self, row: int) -> list[str]: ...
    def update(self, *, range_name: str, values: list[list[Any]], **kwargs: Any) -> Any: ...
    def append_rows(self, values: list[list[Any]], **kwargs: Any) -> Any: ...
    def batch_update(self, data: list[dict[str, Any]], **kwargs: Any) -> Any: ...

    @property
    def title(self) -> str: ...

    @property
    def col_count(self) -> int: ...

    @property
    def row_count(self) -> int: ...

    def resize(self, *, rows: int | None = None, cols: int | None = None) -> None: ...

    @property
    def id(self) -> int: ...

    @property
    def spreadsheet(self) -> Any: ...


def col_letter(index: int) -> str:
    """1-based column index to A1 letters."""
    letters = ""
    while index > 0:
        index, rem = divmod(index - 1, 26)
        letters = chr(65 + rem) + letters
    return letters


class GoogleSheetsStorage(Storage):
    def __init__(
        self,
        jobs_ws: Worksheet,
        runs_ws: Worksheet | None = None,
        excluded_ws: Worksheet | None = None,
        health_ws: Worksheet | None = None,
        book: Any | None = None,
    ) -> None:
        self._jobs = jobs_ws
        self._runs = runs_ws
        self._excluded = excluded_ws
        self._health = health_ws
        self._book = book  # the spreadsheet itself, needed to create the Dash_* tabs
        self._row_numbers: dict[str, int] = {}
        self._headers_cache: dict[int, list[str]] = {}

    @classmethod
    def from_env(
        cls, environ: dict[str, str], *, sheet_id: str | None = None
    ) -> GoogleSheetsStorage:
        try:
            import gspread
            from google.oauth2.service_account import Credentials
        except ImportError as exc:  # pragma: no cover
            raise StorageError("gspread and google-auth are required for Sheets storage") from exc
        encoded = environ.get("GOOGLE_SERVICE_ACCOUNT_JSON_B64", "")
        sheet_id = sheet_id or environ.get("GOOGLE_SHEET_ID_JULIET", "")
        if not encoded or not sheet_id:
            raise StorageError(
                "GOOGLE_SERVICE_ACCOUNT_JSON_B64 and GOOGLE_SHEET_ID_JULIET are required"
            )
        try:
            info = json.loads(base64.b64decode(encoded))
            creds = Credentials.from_service_account_info(info, scopes=SCOPES)  # type: ignore[no-untyped-call]
        except Exception as exc:  # noqa: BLE001 - credential decoding errors vary
            raise StorageError(f"could not open the Sheet: {describe_sheets_error(exc)}") from exc

        try:
            book = call_with_retry(
                "open the Sheet",
                lambda: gspread.authorize(creds).open_by_key(sheet_id),
                max_total_sleep=READ_MAX_TOTAL_SLEEP_S,
            )
        except Exception as exc:  # noqa: BLE001 - third-party errors vary
            raise StorageError(f"could not open the Sheet: {describe_sheets_error(exc)}") from exc

        # One metadata read resolves every tab. gspread's book.worksheet(title)
        # re-fetches the spreadsheet on each call, and four of those per profile
        # were enough to exhaust the per-minute read quota before any real work.
        tabs = _run(
            "open tabs",
            lambda: {ws.title: cast(Worksheet, ws) for ws in book.worksheets()},
            max_total_sleep=READ_MAX_TOTAL_SLEEP_S,
        )

        def find_tab(title: str) -> Worksheet | None:
            return tabs.get(title)

        def create_tab(title: str, cols: int) -> Worksheet:
            try:
                ws = cast(Worksheet, book.add_worksheet(title=title, rows=1000, cols=cols))
                tabs[title] = ws
                return ws
            except Exception:
                # A create can land even when its response was lost: re-check before replaying.
                existing = {ws.title: cast(Worksheet, ws) for ws in book.worksheets()}.get(title)
                if existing is not None:
                    tabs[title] = existing
                    return existing
                raise

        def tab(title: str, *, cols: int = 20) -> Worksheet:
            found = find_tab(title)
            if found is not None:
                return found
            return _run(f"create tab {title}", lambda: create_tab(title, cols))

        jobs_ws = tab("Jobs", cols=max(20, len(JOBS_HEADERS)))
        return cls(
            jobs_ws,
            tab("Runs"),
            tab("Excluded"),
            tab("Health"),
            book=book,
        )

    # -- reading ------------------------------------------------------------

    def _read(self, *, retry: bool = True) -> tuple[list[str], list[list[str]]]:
        values = (
            _run(
                "read jobs",
                self._jobs.get_all_values,
                max_total_sleep=READ_MAX_TOTAL_SLEEP_S,
            )
            if retry
            else self._jobs.get_all_values()
        )
        if not values:
            return [], []
        return [h.strip() for h in values[0]], values[1:]

    def _ensure_headers(self, wanted: list[str], ws: Worksheet) -> list[str]:
        """Add any missing columns at the end of the header row. Never reorders."""
        headers = self._headers_cache.get(ws.id)
        if headers is None:
            headers = [
                h.strip()
                for h in _run(
                    f"headers:{ws.title} read",
                    lambda: ws.row_values(1),
                    max_total_sleep=READ_MAX_TOTAL_SLEEP_S,
                )
            ]

        missing = [h for h in wanted if h not in headers]
        if not missing:
            self._headers_cache[ws.id] = headers
            return headers

        merged = [*headers, *missing]
        # Keyword arguments: gspread 5 and 6 order the positional ones differently.
        _run(
            f"headers:{ws.title} write",
            lambda: ws.update(
                range_name=f"A1:{col_letter(len(merged))}1",
                values=[merged],
                value_input_option="RAW",
            ),
        )
        log.info("added missing sheet columns", extra={"ctx": {"count": len(missing)}})
        self._headers_cache[ws.id] = merged
        return merged

    def load_index(self) -> list[StoredJob]:
        headers, rows = self._read()
        self._row_numbers = {}
        stored: list[StoredJob] = []
        for offset, cells in enumerate(rows):
            record = {h: (cells[i] if i < len(cells) else "") for i, h in enumerate(headers) if h}
            item = row_to_stored(record)
            if item is None:
                continue
            stored.append(item)
            self._row_numbers[item.job_id] = offset + 2  # header is row 1
        return stored

    # -- writing ------------------------------------------------------------

    def append_jobs(self, jobs: list[Job]) -> None:
        if not jobs:
            return
        headers = self._ensure_headers(JOBS_HEADERS, self._jobs)
        values = []
        for job in jobs:
            row = job_to_row(job)
            values.append([row.get(h, "") for h in headers])
        # A 5xx or a lost response may have applied, so only a clean 429 is replayed.
        _run(
            "append",
            lambda: self._jobs.append_rows(values, value_input_option="RAW"),
            retry_statuses=RATE_LIMIT_ONLY,
            retry_transport=False,
        )

    def update_jobs(self, updates: list[JobUpdate]) -> None:
        if not updates:
            return
        for update in updates:
            validate_update(update.fields)

        def write() -> None:
            # Row positions are resolved per attempt: a retry may follow a user re-sort.
            # Read shares this attempt's budget so a transient read failure is not retried twice.
            headers, rows = self._read(retry=False)
            id_col = headers.index("job_id") if "job_id" in headers else -1
            row_numbers = {
                cells[id_col]: offset + 2
                for offset, cells in enumerate(rows)
                if id_col >= 0 and len(cells) > id_col and cells[id_col]
            }
            data: list[dict[str, Any]] = []
            for update in updates:
                row_number = row_numbers.get(update.job_id)
                if row_number is None:
                    continue
                for column, value in update.fields.items():
                    if column not in headers:
                        continue
                    cell = f"{col_letter(headers.index(column) + 1)}{row_number}"
                    data.append({"range": cell, "values": [[safe_cell(value)]]})
            if data:
                self._jobs.batch_update(data, value_input_option="RAW")

        _run("update", write)

    def _append_dicts(
        self, ws: Worksheet, wanted: list[str], rows: list[dict[str, str]], what: str
    ) -> None:
        if not rows:
            return
        headers = self._ensure_headers(wanted, ws)
        # A 5xx or a lost response may have applied, so only a clean 429 is replayed.
        _run(
            f"{what} append",
            lambda: ws.append_rows(
                [[safe_cell(r.get(h, "")) for h in headers] for r in rows],
                value_input_option="RAW",
            ),
            retry_statuses=RATE_LIMIT_ONLY,
            retry_transport=False,
        )

    def append_run(self, row: dict[str, str]) -> None:
        if self._runs is not None:
            self._append_dicts(self._runs, RUNS_HEADERS, [row], "run log")

    def append_excluded(self, records: list[ExcludedRecord]) -> None:
        if self._excluded is not None:
            self._append_dicts(
                self._excluded,
                EXCLUDED_HEADERS,
                [excluded_to_row(r) for r in records],
                "excluded log",
            )

    def load_excluded_ids(self) -> set[str]:
        if self._excluded is None:
            return set()
        values = _run(
            "read excluded",
            self._excluded.get_all_values,
            max_total_sleep=READ_MAX_TOTAL_SLEEP_S,
        )
        if not values or "job_id" not in values[0]:
            return set()
        col = [h.strip() for h in values[0]].index("job_id")
        return {row[col] for row in values[1:] if len(row) > col and row[col]}

    def load_rows(self) -> list[dict[str, str]]:
        headers, rows = self._read()
        return [
            {h: (cells[i] if i < len(cells) else "") for i, h in enumerate(headers) if h}
            for cells in rows
        ]

    # -- Phase 7: health history, generic tables, deletion ------------------------

    def append_source_runs(self, runs: list[SourceRun]) -> None:
        if self._health is not None:
            self._append_dicts(
                self._health, HEALTH_HEADERS, [source_run_to_row(r) for r in runs], "health log"
            )

    def _worksheet(self, table: str) -> Worksheet:
        sheet = {
            "jobs": self._jobs,
            "excluded": self._excluded,
            "runs": self._runs,
            "health": self._health,
        }.get(table)
        if sheet is None:
            raise StorageError(f"the {table} tab is not configured")
        return sheet

    @staticmethod
    def _values(ws: Worksheet) -> tuple[list[str], list[list[str]]]:
        values = _run(
            f"read {ws.title}",
            ws.get_all_values,
            max_total_sleep=READ_MAX_TOTAL_SLEEP_S,
        )
        return ([h.strip() for h in values[0]], values[1:]) if values else ([], [])

    def load_table(self, table: str) -> list[dict[str, str]]:
        headers, rows = self._values(self._worksheet(table))
        return [
            {h: (cells[i] if i < len(cells) else "") for i, h in enumerate(headers) if h}
            for cells in rows
        ]

    def delete_rows(self, table: str, key_column: str, keys: set[str]) -> int:
        """One batched request, highest rows first so earlier row numbers stay valid."""
        ws = self._worksheet(table)
        if not keys:
            return 0

        def delete() -> int:
            # Row positions are resolved per attempt: a retry may follow a user re-sort.
            headers, rows = self._values(ws)
            if key_column not in headers:
                return 0
            col = headers.index(key_column)
            numbers = [
                offset + 2
                for offset, cells in enumerate(rows)
                if len(cells) > col and cells[col] in keys
            ]
            if not numbers:
                return 0
            ranges: list[list[int]] = []
            for number in sorted(numbers, reverse=True):
                if ranges and ranges[-1][0] == number + 1:
                    ranges[-1][0] = number
                else:
                    ranges.append([number, number])
            requests = [
                {
                    "deleteDimension": {
                        "range": {
                            "sheetId": ws.id,
                            "dimension": "ROWS",
                            "startIndex": first - 1,
                            "endIndex": last,
                        }
                    }
                }
                for first, last in ranges
            ]
            ws.spreadsheet.batch_update({"requests": requests})
            return len(numbers)

        # A 5xx or a lost response may have applied, so only a clean 429 is replayed.
        deleted = _run(
            "delete",
            delete,
            retry_statuses=RATE_LIMIT_ONLY,
            retry_transport=False,
        )
        self._row_numbers = {}
        return deleted

    # -- Phase 8: dashboard tabs --------------------------------------------------

    def write_dashboard(self, tables: list[DashboardTable]) -> None:
        """Rewrite each Dash_* tab completely. Looker Studio reads one worksheet per data source.

        Dates are written as Sheets serial numbers and the date columns get a date number format,
        because Looker only reads a column as a date if the cells are real Sheets dates. Blank
        values are written as "" so a shrinking table never leaves stale cells behind.
        """
        book = self._book
        if book is None:
            raise StorageError("the spreadsheet handle is needed to write dashboard tabs")

        # Decided once per table, before the first write. Recomputing it on a retry would
        # mistake the header just written by the failed attempt for an already-formatted tab.
        needs_format: dict[str, bool] = {}

        def rewrite() -> None:
            # A full rewrite is idempotent, so the whole pass may be replayed safely.
            existing = {ws.title: ws for ws in book.worksheets()}
            for table in tables:
                ws = existing.get(table.name)
                created = ws is None
                if ws is None:
                    ws = book.add_worksheet(
                        title=table.name, rows=max(len(table.rows) + 1, 2), cols=len(table.headers)
                    )
                matrix = [list(table.headers)] + [
                    [sheet_value(cell) for cell in row] for row in table.rows
                ]
                if created:
                    # A recreated tab lost its formats, even if an earlier pass formatted it.
                    needs_format[table.name] = True
                elif table.name not in needs_format:
                    previous_header = [h.strip() for h in ws.row_values(1)]
                    # Formats persist, so a matching layout is left alone on later refreshes.
                    needs_format[table.name] = previous_header != table.headers
                ws.resize(
                    rows=max(len(matrix), 2), cols=len(table.headers)
                )  # also drops leftover rows
                ws.update(range_name="A1", values=matrix, value_input_option="RAW")
                if needs_format[table.name]:
                    self._format_dashboard_tab(ws, table)
                    needs_format[table.name] = False

        _run("dashboard write", rewrite)

    @staticmethod
    def _format_dashboard_tab(ws: Worksheet, table: DashboardTable) -> None:
        patterns = {"date": "yyyy-mm-dd", "datetime": "yyyy-mm-dd hh:mm"}
        requests: list[dict[str, Any]] = [
            {
                "updateSheetProperties": {
                    "properties": {"sheetId": ws.id, "gridProperties": {"frozenRowCount": 1}},
                    "fields": "gridProperties.frozenRowCount",
                }
            }
        ]
        for header, kind in table.formats.items():
            if header not in table.headers or kind not in patterns:
                continue
            column = table.headers.index(header)
            requests.append(
                {
                    "repeatCell": {
                        "range": {
                            "sheetId": ws.id,
                            "startRowIndex": 1,
                            "startColumnIndex": column,
                            "endColumnIndex": column + 1,
                        },
                        "cell": {
                            "userEnteredFormat": {
                                "numberFormat": {
                                    "type": "DATE_TIME" if kind == "datetime" else "DATE",
                                    "pattern": patterns[kind],
                                }
                            }
                        },
                        "fields": "userEnteredFormat.numberFormat",
                    }
                }
            )
        ws.spreadsheet.batch_update({"requests": requests})
