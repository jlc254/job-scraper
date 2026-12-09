# Verification log — PostgreSQL audit (job-scraper)

**Wave:** 5 (issue #25, Task 19). One row per item in section G of
[`postgresql-audit-report.md`](postgresql-audit-report.md), in the same order and
wording. Results are `PASS`, `FAIL`, or `BLOCKED (reason)`; commands are shown, but
**no query output containing real data is reproduced here** — only counts, verdicts,
and plan shapes.

**Date of this log:** 2026-12-09. Production `main` = `br-green-butterfly-b5opvq53`
(PostgreSQL 18.7, migrations `001`–`007` applied, 169 jobs, 2 profiles).

| # | Section-G item | Result | Date | Command / evidence |
|---|---|---|---|---|
| 1 | `SELECT current_user;` from the dashboard runtime reports `jobs_reader` | BLOCKED (needs a temporary protected diagnostic route plus a redeploy; not added) | — | Not run |
| 2 | `pg_stat_activity` during dashboard traffic shows `jobs_reader` | PASS | 2026-11-02/03 | Before/after sampling under load in [`role-verification.md`](role-verification.md); sampled while production was bound to `drill/2026-11-02` |
| 3 | `rolconfig` shows the configured timeouts for both `jobs_%` roles | PASS | 2026-12-09 | `SELECT rolname, rolconfig FROM pg_roles WHERE rolname LIKE 'jobs_%';` → publisher `statement_timeout=120s`, `lock_timeout=10s`; reader `statement_timeout=15s`, `lock_timeout=3s`, `idle_in_transaction_session_timeout=60s` |
| 4 | `SELECT pg_sleep(60);` as `jobs_reader` fails at the statement timeout | BLOCKED (no reader credential in the verification environment; `SET ROLE` does not apply `rolconfig` because settings load at login, and one statement call cannot combine `SET ROLE` with `pg_sleep`) | — | Not run |
| 5 | `psql "…?sslmode=require"` succeeds; `sslmode=disable` fails | PASS | 2026-12-09 | psycopg 3.3.6 (same libpq path; `psql` not installed): `sslmode=require` returns `1`; `sslmode=disable` → `ERROR: connection is insecure (try using sslmode=require)` |
| 6 | `has_table_privilege('jobs_publisher','schema_migrations','INSERT')` false; reader→`jobs` INSERT false | PASS | 2026-12-09 | Privilege matrix re-checked on `main`: publisher INSERT/UPDATE/DELETE on `schema_migrations` = false; reader INSERT/UPDATE/DELETE on `jobs` = false. Recorded deviation: reader holds `SELECT` on `schema_migrations` (see [`security-decisions.md`](security-decisions.md) §5) |
| 7 | `gitleaks detect --no-banner` returns no findings; CI fails on a committed test secret | PASS | 2026-12-09 | `gitleaks detect --no-banner --redact` over a full clone: 188 commits / ~314.66 MB scanned, no leaks. CI probe run `41808220695` failed the `secrets` job as designed (2026-11-26) |
| 8 | `SELECT * FROM pg_stat_statements …` returns data after the extension is installed | PASS | 2026-12-09 | `SELECT count(*) FROM pg_stat_statements;` → 105 statements on `main` (migration 005) |
| 9 | `EXPLAIN (ANALYZE, BUFFERS)` for list, count, search recorded in `docs/database/` | PASS | 2026-12-09 | [`query-plans.md`](query-plans.md): list → `jobs_profile_score_idx` + incremental sort; count → index-only `jobs_profile_tier_score_idx`; search → seq scan over 169 rows, justified |
| 10 | `idx_scan` reviewed; zero-scan indexes explained, not deleted | PASS | 2026-12-09 | `SELECT indexrelname, idx_scan FROM pg_stat_user_indexes WHERE relname='jobs';` — 8 indexes, 6 used; `jobs_deadline_idx` and `jobs_skills_idx` at 0 explained and retained in [`query-plans.md`](query-plans.md) §5 |
| 11 | Two concurrent publishes serialize; `publish_meta.job_count` equals `count(*)` per profile | PASS | 2026-12-09 | `tests/test_neon_integration.py::test_concurrent_publishes_for_different_profiles_do_not_block` and `::test_concurrent_publishes_same_profile_serialize` → 2 passed against scratch DB `w5_verify` (no `devtest` branch exists). Not run against production |
| 12 | `publish_meta` LEFT JOIN `jobs` returns zero rows | PASS | 2026-12-09 | `SELECT p.profile FROM publish_meta p LEFT JOIN jobs j USING (profile) GROUP BY 1 HAVING count(j.*) <> max(p.job_count);` → 0 rows on `main` |
| 13 | Guard tests pass: empty result, >50 % collapse, empty keep-list, retention >50 % block | PASS | 2026-12-09 | `.venv/bin/python -m pytest -q tests/test_publish.py tests/test_publish_profiles.py tests/test_retention.py` → 69 passed. Covers `test_guard_zero_rows_blocked_even_with_force` (empty result / empty keep-list), `test_guard_collapse_blocked_unless_forced`, `test_a_plan_that_deletes_most_of_the_sheet_is_blocked` |
| 14 | `count(*)` of `match_score` outside 0–100 is zero after the CHECK | PASS | 2026-12-09 | `SELECT count(*) FROM jobs WHERE match_score NOT BETWEEN 0 AND 100;` → 0 (migration 007 on `main`; constraint `jobs_match_score_range` present) |
| 15 | `DISTINCT application_status` matches the allowed set exactly | PASS | 2026-12-09 | `SELECT DISTINCT application_status FROM jobs;` → `["New"]`; `count(*) FILTER (WHERE application_status IS NULL)` → 0 (migration 007 on `main`) |
| 16 | A manual snapshot exists and its creation time is recorded | PASS | 2026-11-02 | `drill-pitr-2026-11-02`, created `2026-11-02T12:53:59Z`. The `baseline-*` snapshot is still owed because Free tier allows one at a time |
| 17 | The drill branch shows `live = recorded` per profile with a FULL OUTER join | PASS | 2026-11-02 | [`restore-drill.md`](restore-drill.md) |
| 18 | The most recent external dump restores into a scratch branch with matching row counts | PASS | 2026-11-26 | Run `45720131358`, branch `verify/db-backup-20261126`, exit 0 ([`recovery-baseline.md`](recovery-baseline.md)) |
| 19 | Drill duration recorded and compared to the stated RTO | PASS | 2026-12-09 | `1.995 s` control-plane restore (2026-11-02) + `6.544 s` production redeploy created→ready (2026-12-08) = **8.5 s** measured RTO, derived in [`recovery.md`](recovery.md) §1 |
| 20 | A deliberately failed workflow produces a notification a human receives | BLOCKED (notification preferences live outside the repository; the failure path was not fired) | — | Not run |
| 21 | A backdated `published_at` triggers the freshness alert | PASS | 2026-12-09 | Age comparison exercised without mutating data: `python scripts/db_health.py --max-age-hours 1 …` → exit 1, two stale-profile problems (6.0 h vs 1 h limit) |
| 22 | Thresholds for size, branches, and CU-hours fire when temporarily lowered | PASS | 2026-12-09 | Size: `--max-storage-mb 1` → exit 1, `storage critical: 10.3 MB of the 1 MB cap (1030%)`. Branches, with the live count of 2: `check(branch_count=2, max_branches=2)` → `branches critical: 2 of the 2 branch cap (100%)`. CU-hours, with the live `compute_time_seconds` figure: `check(cu_hours=1.302, max_cu_hours=1)` → `compute critical: 1.3 of the 1 CU-hour cap (130%)`; egress at 4.5 GB → `egress critical: 4.50 GB of the 5 GB cap (90%)`; all live figures at the plan caps → `[]`. `scripts/db_health.py` gained `--max-cu-hours` (default 100) and `--max-transfer-gb` (default 5), both passed by `daily.yml`; a configured-but-failing usage fetch is reported as `usage check failed`, never as a clean skip. End to end with the real secrets: manual `workflow_dispatch` of `daily.yml` (mode `dry-run`, run `48245508740`) → `{"cu_hours": 1.39, "egress_gb": 0.0, "heartbeat": "configured", "problems": []}` |
| 23 | `neonctl branches list` shows ≤ 3 branches after cleanup, and CI preview runs leave none behind | BLOCKED (3 branches exist — `main`, `drill/2026-11-02`, and the PR's `preview/db/w5-recovery-and-verification` — so the cap holds; the drill branch is still awaiting teardown, and the preview branch is created and deleted by the preview workflow around PR #48) | 2026-12-09 | `tools.neon.list_branches` on project `autumn-rain-77812061` |
| 24 | Applying all migrations to an empty branch reproduces `main`'s schema | PASS | 2026-12-09 | Fresh DB `w5_verify`; `scripts/migrate.py` applies `001`–`007`; `scripts/schema_dump.sh … \| diff -u docs/database/schema.sql -` → exit 0 |
| 25 | A modified historical migration fails the checksum check in CI | PASS | 2026-12-09 | `tests/test_migrate.py::test_tampered_migration_exits_3_then_accept_checksums_exits_0` → exit 3, then `--accept-checksums` exit 0 |
| 26 | The migration test job fails on a deliberately broken migration | PASS | 2026-12-09 | Added `migrations/999_broken.sql`, ran the CI step locally: `migration 999_broken is not valid SQL: syntax error at end of input`, exit 4 |
| 27 | `schema_migrations` has no write grant for application roles after the checksum migration | PASS | 2026-12-09 | `has_table_privilege` matrix on `main`: INSERT/UPDATE/DELETE false for both `jobs_publisher` and `jobs_reader` |

## Residual risks accepted

- No IP allowlisting on Free tier (compensated per [`security-decisions.md`](security-decisions.md)).
- No RLS; isolation is application-side only.
- 1-day metric retention and no platform log export (Free tier).
- 6-hour PITR window. A loss noticed inside it has an RPO of **≤ 6 h**; later than that it depends on the weekly dump, so the honest worst-case RPO is **≤ 7 days** (see [`recovery.md`](recovery.md) §1).
- In-memory `pg_stat_statements` stats reset on scale-to-zero; the recorded baseline is a snapshot, not a rolling history.
- Production is still bound to `drill/2026-11-02`; `main` stays stale until the teardown in [`recovery.md`](recovery.md) §2.3 is completed. Migrations `005`–`007` **are** applied on `main`, but the next publish still lands on the drill branch.
- CU-hours and egress are checked only when `NEON_API_KEY`/`NEON_PROJECT_ID` are configured; CI has them, a local run prints a skip notice. The counters are period-to-date, not projected, so a fast burn is reported after it happens rather than ahead of it (item 22).
- Alert delivery to a human has not been verified (item 20).
- The `jobs_reader` grant on `schema_migrations` is wider than `002_roles.sql` documents (item 6).
