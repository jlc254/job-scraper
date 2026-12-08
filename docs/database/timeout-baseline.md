# Timeout baseline — role ceilings for `jobs_reader` and `jobs_publisher`

- **Finding:** SEC-05 (bound runaway statements per role)
- **Migration:** `migrations/006_role_timeouts.sql`
- **Status:** **partially verified** — `005`–`007` are applied to `main` and to
  `preview/db/w4-schema-hardening`, and the reader ceiling was proven live by a
  real password login (2026-12-07). The dashboard-traffic measurement still has
  not run on the production branch: production reads `drill/2026-11-02`, which
  remains at `001`–`004`. A 15 s ceiling that cuts off a healthy dashboard query
  is a defect, not a fix.

## Why measure first

A role-level timeout is a bet that every healthy statement finishes below it.
If the bet is wrong, the dashboard fails during normal use. So the ceiling is
chosen from observed statements, not from a round number: measure the slowest
normal query, add margin, and keep the ceiling low enough that it still bounds a
runaway.

`pg_stat_statements` exposes `mean_exec_time`, `max_exec_time` and
`total_exec_time`, but **no percentile**. The slowest observed execution
(`max_exec_time`) is therefore used as a conservative upper bound: it is at
least as large as p99 and usually larger, so a ceiling derived from it cannot be
too low for the observed traffic. It can still be too low for traffic that has
not run yet, which is why the live checklist loads the dashboard before
sign-off.

## Measurement procedure

### Reader ceiling

1. Load the dashboard so its real statements are recorded: the list page with a
   full-text search and all filters, the count query, the five-way facet
   `UNION ALL`, the skill facet, and the overview. Paginate once so the `OFFSET`
   path is exercised.
2. Read the slowest recorded statements:

   ```sql
   SELECT calls,
          round(mean_exec_time::numeric, 1)  AS mean_ms,
          round(max_exec_time::numeric, 1)   AS max_ms,
          round(total_exec_time::numeric, 1) AS total_ms,
          left(regexp_replace(query, '\s+', ' ', 'g'), 90) AS query
   FROM pg_stat_statements
   WHERE query ILIKE '%jobs%'
   ORDER BY max_exec_time DESC
   LIMIT 10;
   ```

3. Choose `statement_timeout` above the slowest **normal** dashboard query with
   margin. If a routine query's `max_exec_time` is already near the ceiling,
   raise the ceiling instead of shipping a timeout that breaks the dashboard.
   If the view is empty (compute restarted, or no traffic since install), load
   the dashboard once and re-run.

### Publisher ceiling

`statement_timeout` is a per-statement limit, not a transaction limit, so the
wall time of a whole publish is the wrong input. Measure the slowest individual
SQL statement (or batched statement) a publish issues — via `pg_stat_statements`
after a real publish, or by timing each statement — and size
`statement_timeout` above that value with margin. Time one real publish only to
confirm the end-to-end path:

```bash
python main.py publish --only <profile>
```

If any single statement the publish issues takes over `60s`, raise
`jobs_publisher.statement_timeout` to `300s` before applying.

Record both numbers below, with the query and the value that justified each
ceiling.

## Local dry run — 2026-12-07 (not the live number)

A full local run proves the procedure and the migration chain; it does **not**
replace the Neon measurement, because row counts and hardware differ.

- **Server:** `postgres:18` in Docker, `shared_preload_libraries=pg_stat_statements`.
- **Schema:** migrations `001`–`007` applied from an empty database.
- **Data:** 10,000 synthetic rows for one profile, then `ANALYZE jobs`.
- **Session:** superuser, measuring the statements the dashboard issues. (The
  measurement does not need the ceiling active, and `SET ROLE` would not have
  applied it anyway — see the note below.)

| Dashboard statement | calls | max_ms | total_ms |
| --- | ---: | ---: | ---: |
| Five-way facet `UNION ALL` (source, status, work type, eligibility, employment type) | 1 | **32.0** | 32.0 |
| Skill facet (`unnest(skills_matched)`, `LIMIT 40`) | 1 | **24.5** | 24.5 |
| Filtered list count (search + tier + score + age) | 1 | **8.9** | 8.9 |
| List page 25 (search + tier + score + age, sorted by score) | 1 | **1.3** | 1.3 |

The slowest normal dashboard statement was the facet `UNION ALL` at **32.0 ms**.
The provisional reader ceiling of **15 s** is therefore more than 400× the
observed worst case: it cannot cut a healthy query on this data shape, and it
still bounds a runaway statement. The live run must confirm the number on real
row counts; a slower server or a much larger table can move it, but not by two
orders of magnitude.

`pg_stat_statements` tracked 8 statements after the run, which also proves the
extension is collecting once the compute has the preload.

## Local enforcement check — 2026-12-07

A ceiling that is recorded but not enforced is worse than none: it looks like a
control. The local run therefore logged in as each role and proved each setting
fires.

**`SET ROLE` does not apply `rolconfig`.** Role-level `ALTER ROLE ... SET`
values are applied at *login*. In the first attempt the sleeps ran under
`SET ROLE` and completed in full, which is a false pass — the same mistake in
the live checklist would have "verified" nothing. Every check below uses a real
password login (`psql -U jobs_reader`), not `SET ROLE`.

| Role | Check | Expected | Observed |
| --- | --- | --- | --- |
| `jobs_reader` | `SHOW statement_timeout` on login | `15s` | `15s` |
| `jobs_reader` | `SELECT pg_sleep(20)` | cancel at 15 s | `canceling statement due to statement timeout`, exit 1 |
| `jobs_reader` | `SHOW lock_timeout` on login | `3s` | `3s` |
| `jobs_reader` | `SELECT count(*)` while `jobs` held `ACCESS EXCLUSIVE` by a **separately started, verified** holder session | cancel at 3 s | `canceling statement due to lock timeout` at 4 s |
| `jobs_reader` | idle 65 s inside `BEGIN` | terminate at 60 s | `FATAL: terminating connection due to idle-in-transaction timeout` at 65 s |
| `jobs_publisher` | `SHOW statement_timeout` / `lock_timeout` on login | `2min` / `10s` | `2min` / `10s` |
| `jobs_publisher` | `SELECT pg_sleep(200)` | cancel at 120 s | `canceling statement due to statement timeout`, exit 1, 121 s elapsed |

The elapsed times are wall-clock including container startup, so the small
overshoot over each ceiling (1–5 s) is the harness, not the timeout.

## Live enforcement check — 2026-12-07

`006_role_timeouts` was applied to `preview/db/w4-schema-hardening` and to
`main` through `scripts/migrate.py` (owner/direct connection). `pg_roles` on both
branches now shows:

- `jobs_reader`: `statement_timeout=15s`, `lock_timeout=3s`,
  `idle_in_transaction_session_timeout=60s`
- `jobs_publisher`: `statement_timeout=120s`, `lock_timeout=10s`

A real password login as `jobs_reader` against the preview endpoint then read
the effective settings (`15000` / `3000` / `60000` ms) and ran
`SELECT pg_sleep(20)`, which was cancelled at **15.3 s** with
`canceling statement due to statement timeout`. That is the same ceiling proven
locally, now proven through Neon's own role login rather than `SET ROLE`.

`007_integrity_constraints` was verified live at the same time: inserting
`match_score = 101` raised `jobs_match_score_range`, inserting
`application_status = 'Archived'` raised `jobs_application_status_allowed`, and a
valid row was accepted and removed. Both branches held **zero** violating rows
before the constraint was added (main 169 jobs, preview 169, drill 185).

## Provisional ceilings

| Role | Setting | Value | Basis |
| --- | --- | --- | --- |
| `jobs_reader` | `statement_timeout` | `15s` | Local worst case 32.0 ms; live dashboard measurement still pending because production reads `drill/2026-11-02` (unmigrated) |
| `jobs_reader` | `lock_timeout` | `3s` | Read-only role; waiting on a publish lock should fail fast |
| `jobs_reader` | `idle_in_transaction_session_timeout` | `60s` | Read-only role should never hold a transaction open |
| `jobs_publisher` | `statement_timeout` | `120s` | One transaction of batched upserts; live publish timing still pending |
| `jobs_publisher` | `lock_timeout` | `10s` | Fail rather than queue behind a long reader |

Role settings apply at login. Existing pooled connections keep the old values
until the compute is restarted or scales to zero, so `SHOW` on an old session
can disagree with `pg_roles.rolconfig`.

## Live measurement and sign-off (operator checklist)

`005`–`007` are applied to `main` and `preview/db/w4-schema-hardening` (owner
direct DSN through `scripts/migrate.py`). The checks below are split into what
is done and what still needs the branch production reads.

Done on 2026-12-07:

- [x] Connect with the **direct** (non-pooled) owner DSN. `neondb_owner` is the
      role that may install the extension and `ALTER ROLE`; no superuser was
      granted to an application role.
- [x] Apply `005`, then `006`, then `007` (both branches, in order).
- [x] `pg_extension` shows `pg_stat_statements` 1.12; `pg_stat_statements` was
      collecting (131 tracked statements after the preview apply).
- [x] `pg_roles.rolconfig` shows the settings above on both branches.
- [x] Enforcement through a real `jobs_reader` login: `pg_sleep(20)` cancelled
      at 15.3 s. (No compute restart was needed — a new login picks up
      `rolconfig`.)

Still to do:

- [ ] Set `NEON_DATABASE_URL` to the **owner** direct connection for the branch
      production actually reads (`drill/2026-11-02` as of 2026-12-07) before
      applying — the documented `NEON_DATABASE_URL` host points at `main`, so
      applying as configured leaves production unmigrated. Restore it to `main`
      afterwards. Apply outside the 03:07 and 13:07 UTC publish windows.
- [ ] Load the dashboard against that branch with search and filters, then run
      the reader query above. Record the **max_ms** and the query in this file,
      replacing the local 32.0 ms figure if it is larger.
- [ ] Time one real publish and record the duration.
- [ ] Re-run the remaining enforcement checks as real logins (lock wait, idle
      in transaction, publisher sleep) on the production branch.

A command that succeeds means the settings did not reach the session, not that
the ceiling is unnecessary. If the reader worst case is above roughly 5 s, raise
`jobs_reader.statement_timeout` before sign-off; if a publish takes over 60 s,
raise `jobs_publisher.statement_timeout` to `300s`. If `006` has already been
applied, make the change in a new migration rather than editing the applied
file.

## Rollback

No data is touched. `RESET` clears the role settings; re-running `006` through
the migration runner will **not** reapply them because `schema_migrations` still
marks `006` as applied (the runner skips applied versions). Either remove the
`006_role_timeouts` row from `schema_migrations` (or reset the database) before
re-running, or reapply the settings directly:

```sql
ALTER ROLE jobs_reader SET statement_timeout = '15s';
ALTER ROLE jobs_reader SET lock_timeout = '3s';
ALTER ROLE jobs_reader SET idle_in_transaction_session_timeout = '60s';
ALTER ROLE jobs_publisher SET statement_timeout = '120s';
ALTER ROLE jobs_publisher SET lock_timeout = '10s';
```

Apply the same tracking fix (remove the relevant `schema_migrations` entry or
reset the database) when rolling back `005` before reapplying, or drop and
reinstall it explicitly. `005` rolls back with `DROP EXTENSION pg_stat_statements`.
Dropping it loses only the collected statistics, never application data.

A successful `SELECT count(*)` alone does not prove configuration propagation: it also
succeeds when the blocker session was never started. Before diagnosing a lock-timeout
failure, start the holder session explicitly, verify it holds the lock (for example
via `pg_locks`), and inspect `SHOW lock_timeout` / `SHOW statement_timeout` on the
reader session.

## Caveats

- Role settings (`rolconfig`) are applied at **login**, not by `SET ROLE`. A
  check run with `SET ROLE` proves nothing; log in as the role.
- `pg_stat_statements` is instance-wide, not per role. It is an upper bound for
  what the dashboard may issue, not proof that the reader issued every row.
- Free-tier statistics are in memory and reset on scale-to-zero. That is
  acceptable: the ceiling does not depend on history surviving a restart.
- Installing the extension without the preload succeeds, but reading the view
  fails with `pg_stat_statements must be loaded via "shared_preload_libraries"`.
  Neon already preloads it; a plain `postgres:18` container must be started with
  `postgres -c shared_preload_libraries=pg_stat_statements` to reproduce the
  local run above.
