-- 005_pg_stat_statements.sql
-- PERF-02: the extension is already in shared_preload_libraries but was never installed,
-- so per-statement latency and call counts are invisible. Installing it only defines the
-- view; the server collects stats once the compute has been restarted with the preload.
-- Neon Free: supported, but stats are in-memory and reset on scale-to-zero.
-- Run as the project owner role on the DIRECT (non-pooled) connection string.
-- Idempotent: safe to rerun.

CREATE EXTENSION IF NOT EXISTS pg_stat_statements WITH SCHEMA public;

INSERT INTO schema_migrations (version) VALUES ('005_pg_stat_statements') ON CONFLICT DO NOTHING;
