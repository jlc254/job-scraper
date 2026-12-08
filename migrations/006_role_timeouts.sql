-- 006_role_timeouts.sql
-- SEC-05: bound how long the application roles may run a statement, wait for a lock, or
-- sit idle inside an open transaction. Values are role-level defaults, so they survive
-- reconnects; they apply at login, so existing pooled sessions keep the old values until
-- the compute recycles.
--
-- The ceilings below are PROVISIONAL. `docs/database/timeout-baseline.md` records the
-- measurement procedure and the operator checklist; confirm both numbers against a real
-- dashboard load and a real publish before treating them as final. A timeout that cuts
-- off a healthy query is a defect, not a fix.
-- Run after 002_roles.sql as a role allowed to ALTER ROLE (the project owner).
-- Idempotent: safe to rerun.

DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'jobs_reader') THEN
    RAISE EXCEPTION 'Role jobs_reader does not exist. Run 002_roles.sql first.';
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'jobs_publisher') THEN
    RAISE EXCEPTION 'Role jobs_publisher does not exist. Run 002_roles.sql first.';
  END IF;
END
$$;

-- Endpoint reads: the measured worst case must fit with margin (provisional 15s).
ALTER ROLE jobs_reader SET statement_timeout = '15s';
ALTER ROLE jobs_reader SET lock_timeout = '3s';
ALTER ROLE jobs_reader SET idle_in_transaction_session_timeout = '60s';

-- Twice-daily publish: one transaction, many batched upserts (provisional 120s).
ALTER ROLE jobs_publisher SET statement_timeout = '120s';
ALTER ROLE jobs_publisher SET lock_timeout = '10s';

INSERT INTO schema_migrations (version) VALUES ('006_role_timeouts') ON CONFLICT DO NOTHING;
