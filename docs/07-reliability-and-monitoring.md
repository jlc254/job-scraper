# 07. Reliability and Monitoring
 
Principle: a failure in one source, one job or one message never stops the run.
 
## Failure handling
| Failure | Handling |
|---|---|
| Timeout | Connect 5 s, read 20 s. Total of 4 attempts (initial + 3 retries) |
| HTTP 5xx, 408 | Retry with exponential backoff (2 s, 4 s, 8 s) plus jitter |
| HTTP 429 | Honor `Retry-After` (cap 5 minutes). Then mark the source rate-limited for this run. No hammering |
| HTTP 401, 403 | No retry. Mark source blocked, alert, stop that source. Never work around |
| HTTP 404 or 410 | No retry. Log and mark the URL invalid |
| Invalid or dangerous URL | Dropped and counted (see SSRF rules in doc 08) |
| Changed HTML or JSON shape | Required-field check per record. If more than 30% of records fail parsing, mark the source degraded and save a sanitized sample for debugging |
| Missing fields | Optional fields become null. Missing required fields (title, company, URL) drop the record and count it |
| Duplicate jobs | Handled by dedupe (doc 05) |
| Zero results | Compare with the source's median of recent runs. A sudden zero raises a degraded alarm (usually a layout or API change) |
| Partial scrape | Keep what parsed, record counts, report as partial |
| Storage failure | Retry the whole persist once. Each Sheet call inside that attempt already retries transient errors (see the Sheets rows below), so per-call attempts stack under this single retry. If it still fails, upload results as a GitHub Actions artifact (e.g., `output/unsaved-*.json`) and alert. No data lost |
| Sheets API 429 | Retry every call, including `append_rows` and `delete_rows`: a 429 means the request was rejected and nothing applied. Exponential backoff plus jitter, honoring `Retry-After` (cap 60 s, 90 s total) |
| Sheets API 500, 502, 503, 504 | Retry only idempotent calls: reads, header repair, exact cell updates and full dashboard rewrites. `append_rows` and `delete_rows` surface the error immediately, because the write may already have applied |
| Sheets API 401, 403, 404 | No retry. The `StorageError` message names the HTTP status and reason, so the CI log says what actually failed |
| Sheets API transport error | Retry idempotent calls (reads, header repair, exact cell updates, full rewrites). Never replay `append_rows` or `delete_rows`, where a lost response may already have landed |
| Telegram failure | Retry. If it fails, results remain in the Sheet and the next run resends unsent jobs (via `notified_at`) |
| Whole run crash | Workflow failure alert. Optional dead-man's-switch ping (for example a Healthchecks.io free check) so silence also raises an alarm |
 
## Per-source status
Each source ends a run as one of: `ok`, `degraded`, `partial`, `rate_limited`, `blocked`, `failed`, `skipped`. Three consecutive non-ok runs (excluding `skipped`) trigger a prominent alert. A source is never silently dropped.
 
## Logging
- Structured JSON logs with run ID, source, event, counts and timings.
- Levels: INFO for progress, WARNING for degraded, ERROR for failures.
- Redaction: API keys, tokens, chat IDs and query-string secrets are removed before logging (Adzuna sends its key as a query parameter, so URLs are logged without query strings).
- Never log full descriptions or scraped personal data.
## Run report (sent to Telegram and stored in the Runs tab)
```text
RUN 2026-10-01 03:00 UTC  (2m 41s)
himalayas: ok, 34 found, 5 new
greenhouse(6 boards): ok, 12 found, 2 new
adzuna: partial, 0 results for Kenya (check coverage)
Excluded: 9 (7 region-restricted, 2 scam patterns)
```
 
## Testing strategy
| Level | What | How |
|---|---|---|
| Unit | Normalizer, dedupe, filters, scorer, PII scrubber, URL canonicalizer, robots checker | pytest with table-driven cases |
| Contract | Each adapter against saved real responses in `tests/fixtures/` | respx mocks, no live network |
| Integration | Full pipeline with fake storage and fake Telegram | In-memory storage implementation |
| Golden | Scoring examples from doc 06 must produce the documented scores | Regression test on `scoring.yaml` changes |
| Resilience | Timeouts, 429, 500, malformed JSON, empty feed | Injected failures |
| Live smoke (manual) | `sources check` against real sites, low volume | Run by the owner, not in CI |
 
CI (GitHub Actions on push): ruff, mypy, pytest, pip-audit. CI never calls live job sites.
 
