# Security decisions — job-scraper (Neon Free Tier)

**Status:** Wave 5 (issue #25, Task 18). Companion to
[`postgresql-audit-report.md`](postgresql-audit-report.md) (findings SEC-02, SEC-03,
SEC-04, INT-02, SEC-01). "Free tier does not offer it" is recorded here as a
constraint and paired with the control that does apply.

## 1. No row-level security (SEC-02) — accepted

- **Decision:** RLS is not enabled on `jobs` or `publish_meta`.
- **Why:** The product has two personas in one deployment, not multiple tenants. `WHERE profile = $1` filters results to the visitor's selected profile; it is not access isolation, and the dashboard's `resolveProfile` lets a visitor select any published profile, so a visitor is not prevented from viewing another profile's published rows. RLS keyed on a session variable would silently return zero rows wherever the setting is absent — `current_setting('app.profile')` raises when the setting is absent unless `missing_ok = true` is passed, while silent zero rows require `missing_ok = true` — which is worse than a visible error.
- **Compensating controls:** read-only `jobs_reader` role (SELECT only); profile-scoped queries; gitleaks in CI; credential rotation runbook; regression tests on query paths.
- **Revisit when:** the product becomes genuinely multi-tenant, or a third persona is added without a code review of every query path.

## 2. No network allowlisting (SEC-03) — accepted, plan-limited

- **Decision:** The database accepts public connections (`block_public_connections = false`). IP Allow is a Scale-plan feature and is not available on Free.
- **Constraint (not a control):** "Free tier does not offer it."
- **Compensating controls:** production credentials live in GitHub and Vercel secret stores; a git-ignored, untracked local `.env` holds real development values and is never committed; `gitleaks` runs in CI on every push and pull request; publisher and reader secrets are step-scoped, never job-wide; rotation runbook with publisher-first ordering; annual rotation and rotation on any suspicion.
- **Revisit when:** a compliance requirement demands network restriction, or the project moves to the Scale plan.

## 3. `ssl = off` on the compute node (SEC-04) — correct, not a finding

- **Decision:** Do not attempt to enable SSL on the compute node.
- **Why:** Neon terminates TLS at the proxy; client-to-proxy traffic is encrypted and unencrypted connections are rejected. The compute node sees plaintext only inside Neon's trust boundary.
- **Compensating control:** every client connection string requires TLS; `sslmode=require` is the floor and the DSNs read during this audit (local `.env`, publisher connection) use `sslmode=require`. Verified 2026-12-09 with psycopg 3.3.6: `sslmode=require` connects and returns `1`, while `?sslmode=disable` is rejected by the server with `ERROR: connection is insecure (try using sslmode=require)`. (`psql` is not installed on the verification host; psycopg exercises the same libpq path.)
- **Revisit when:** never, unless Neon changes its proxy model.

## 4. No foreign key between `publish_meta` and `jobs` (INT-02) — accepted

- **Decision:** No foreign key links `publish_meta.profile` to `jobs.profile`.
- **Why:** The publish flow replaces a profile's rows (upsert plus stale sweep inside one transaction). A true foreign key would require a `profiles` table and would complicate that flow for no gain at this scale.
- **Compensating controls:** the post-publish assertion `publish_state` (`live == recorded`); the daily `db_health` freshness and plan-limit checks (publish ages, database size, branch count, CU-hours, egress — not cross-table consistency); the zero/collapse guard and profile-scoped deletes in the publish path.
- **Revisit when:** a second writer or a manual edit path is added.

## 5. Database role split (SEC-01, SEC-07) — implemented

- **Decision:** The dashboard authenticates as `jobs_reader` (SELECT only); the publisher authenticates as `jobs_publisher` (DML on `jobs` and `publish_meta` only). Neither is a superuser, neither can create databases or roles, and neither can write `schema_migrations`.
- **Compensating controls:** SCRAM-SHA-256 password encryption; secrets scoped per workflow step; `gitleaks` in CI; rotation runbook; role-level timeouts applied on `main` by migration 006 (`jobs_reader` statement 15 s / lock 3 s / idle-in-transaction 60 s; `jobs_publisher` statement 120 s / lock 10 s), confirmed in `pg_roles.rolconfig` on `main` on 2026-12-09 (verification log item 3). Role settings take effect at login, and `SET ROLE` does not apply them, so a timeout test at a real `jobs_reader` login is still outstanding (verification log item 4). The 2026-12-07 `drill/2026-11-02` role and schema findings remain that branch's last recorded state; it was not re-checked on this pass.
- **Recorded deviation (2026-12-09):** on `main`, `jobs_reader` holds `SELECT` on `schema_migrations`, although `002_roles.sql` grants it only `jobs` and `publish_meta`. The grant matches the `neondb_owner` default privilege for new tables in `public`, so it can reappear whenever a table is created. Narrowing the default privilege alone will not remove the existing `SELECT` grant on `schema_migrations`; an explicit `REVOKE SELECT ON schema_migrations FROM jobs_reader;` is required on the existing table, plus narrowing the default privilege for future tables. `schema_migrations` holds only migration version/checksum rows — no user data — so the security conclusion is unchanged, but the documented scope should be made to match reality when the roles are next touched.
- **Revisit when:** a new route or job needs a permission not already granted — add it deliberately rather than widening the role.

## 6. Accepted risks recorded, not defects

The following are documented accepted risks and also appear in section H of the
audit report: no RLS given the single-tenant-per-persona design; no IP
allowlisting on Free; no compute-level SSL because TLS terminates at the proxy;
no foreign key between `publish_meta` and `jobs` because the publish flow
replaces rows. None of these is a defect at the current scale, and each has the
compensating control listed above.