-- 007_integrity_constraints.sql
-- INT-03: `match_tier`, `profile` and `job_url` already have CHECKs; `match_score` and
-- `application_status` were convention only. INT-03 proposed an 'Archived' status, but the
-- UI, the complete guide and the code that reads statuses use 'Saved' (docs/05-data-model.md,
-- docs/job-scraper-complete-guide.md). 'Saved' is the allowlist entry, so the live data
-- satisfies the constraint with no cleanup.
-- Confirm before applying on Neon:
--   SELECT DISTINCT application_status FROM jobs ORDER BY 1;
--   SELECT count(*) FROM jobs WHERE match_score NOT BETWEEN 0 AND 100;
-- A constraint is validated against existing rows under an ACCESS EXCLUSIVE lock; on the
-- current row count that is momentary, but apply outside the 03:07/13:07 UTC publish windows.
-- Run as the project owner role on the DIRECT (non-pooled) connection string.
-- Idempotent: safe to rerun.

ALTER TABLE jobs DROP CONSTRAINT IF EXISTS jobs_match_score_range;
ALTER TABLE jobs ADD CONSTRAINT jobs_match_score_range
  CHECK (match_score IS NULL OR (match_score >= 0 AND match_score <= 100));

-- Normalize recognized case variants of the canonical statuses before enforcing
-- the CHECK, so rows such as 'saved' are accepted as 'Saved' instead of failing.
UPDATE jobs
SET application_status = CASE lower(application_status)
  WHEN 'new' THEN 'New'
  WHEN 'saved' THEN 'Saved'
  WHEN 'applied' THEN 'Applied'
  WHEN 'interview' THEN 'Interview'
  WHEN 'offer' THEN 'Offer'
  WHEN 'rejected' THEN 'Rejected'
  WHEN 'ignored' THEN 'Ignored'
END
WHERE lower(application_status) IN ('new','saved','applied','interview','offer','rejected','ignored')
  AND application_status NOT IN ('New','Saved','Applied','Interview','Offer','Rejected','Ignored');

ALTER TABLE jobs DROP CONSTRAINT IF EXISTS jobs_application_status_allowed;
ALTER TABLE jobs ADD CONSTRAINT jobs_application_status_allowed
  CHECK (application_status IN ('New', 'Saved', 'Applied', 'Interview', 'Offer', 'Rejected', 'Ignored'));

INSERT INTO schema_migrations (version) VALUES ('007_integrity_constraints') ON CONFLICT DO NOTHING;
