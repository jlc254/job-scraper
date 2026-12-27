# Graph Report - job-scraper  (2026-12-27)

## Corpus Check
- 277 files · ~258,302 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 12 file(s) not represented in the graph (top: (none) 5, .example 2, .in 2)

## Summary
- 4047 nodes · 8294 edges · 247 communities (219 shown, 28 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 644 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `8511c80b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_notifications.py
- test_matching.py
- models/__init__.py
- ConfigError
- source_check.py
- HttpClient
- sqlite.py
- .append_jobs
- Worksheet
- Managed Better Auth: implement login
- PostgreSQL Audit Remediation Implementation Plan
- test_db_dump.py
- Lakebase Postgres Branching
- Part B. Other job boards
- digest.py
- package.json
- skill_dictionary
- Installation & Setup Guide
- health.py
- servers
- test_workflows.py
- test_phase3.py
- test_verify_vercel_project.py
- skill_dictionary
- Neon
- test_storage.py
- weworkremotely.py
- cli.py
- make_job
- TelegramNotifier
- Neon Functions
- 4. Step-by-step installation
- filters.ts
- test_publish.py
- skill_dictionary
- 02. Source Catalog
- 03. Legal and Responsible Use
- 04. Architecture
- 10. Development Plan
- 11. What each phase handled
- pipeline.py
- docs/README.md
- Phase 7 notes: monitoring and reliability hardening
- env
- 00. Product Requirements Document (PRD)
- 1. Functional Requirements
- 06. Matching and Scoring
- 09. Scheduling and Setup
- web
- main
- Job Scraper: Complete Guide
- Looker Studio dashboard
- Phase 8 notes: Looker Studio dashboard
- normalize_job
- 07. Reliability and Monitoring
- google_sheets.py
- sources
- 05. Data Model
- 7. How one run works, and what is stored where
- test_cli_run.py
- 8. Running it day to day
- load_fixture
- test_neon_branch_sweep.py
- digest
- re
- test_retention.py
- 5. The websites it reads
- [id]/page.tsx
- Scorer
- queries.ts
- 12. Quiz and FAQ
- jobscraper/dashboard.py
- AGENTS.md
- himalayas
- PHASE2.md
- PHASE3.md
- community/scoring.yaml
- PHASE5.md
- daily.yml
- lock.sh
- jobscraper
- Neon AI Gateway
- 14. Frontend Dashboard
- Lakebase Postgres
- neon.py
- Semantic Vector Search
- mode
- compilerOptions
- run_publish
- pytest
- publish.py
- dedupe.py
- JobFilters
- Postgres Egress Optimizer
- 11. Coding Standards
- test_neon_integration.py
- Neon publish: wiring it into the repo
- GoogleSheetsStorage
- Neon Object Storage
- 15. Multi-profile
- React
- Job dashboard (frontend)
- next.config.mjs
- neon
- test_dashboard.py
- deploy.yml
- Storage
- PostgresStorage
- name
- Server-side rendering
- fixture
- steps
- neon-postgres/SKILL.md
- env
- app/page.tsx
- Managing Lakebase Search with Drizzle
- Claimable Neon
- verify_vercel_project.sh script
- db.ts
- env
- Full-Text Search with BM25 Ranking
- Setup Flow
- Troubleshooting and Neon-Specific Performance
- settings.py
- Function Triggers
- Logs: CLI, Loki, and SDK pagination
- Optimistic mutations
- Restore drill — first PITR restore of `neondb`
- neon/references/function-triggers.md
- parse-env.md
- sdk.md
- Subscribing to queries
- Role verification — which role does the production dashboard authenticate as?
- steps
- Defining queries
- config/profile.yaml
- profile.example.yaml
- Sentry (errors, logs, and traces)
- Neon Realtime
- FakeNotifier
- create_db_audit_issues.sh
- Production hardening for Neon Functions
- community/profile.yaml
- Mastra agents with Mastra Studio observability
- Shipping native binaries with a Function
- Server-sent events (SSE) on Neon Functions
- neon-functions/SKILL.md
- AI SDK agents on Neon Functions
- breakdown.ts
- deploy-preview
- Defining live queries
- WebSocket Servers
- neon_preview_branch.sh
- FakeAPIError
- Profile Switch Visibility Investigation Report
- env
- test_source_check.py
- preview.yml
- test_adapters.py
- PostgreSQL Audit — job-scraper (Neon Free Tier)
- Security
- _run
- cli.sh
- wave-0.md
- wave-1.md
- wave-2.md
- parse_user_date
- wave-4.md
- wave-5.md
- test_migrate.py
- D. Detailed findings
- Integrity
- Migrations
- Performance
- 08. Security
- PR Violations Investigation Report
- Clock
- profiles
- test_db_health.py
- steps
- industry_keywords
- with
- postgres
- Lakebase Postgres Branching
- migrate.py
- check_guard
- Client-side reactivity
- csv
- conftest.py
- Timeout baseline — role ceilings for `jobs_reader` and `jobs_publisher`
- updates
- db_health.py
- jobs
- Postgres Egress Optimizer
- steps
- neon/SKILL.md
- Getting started with Neon: skills, CLI, MCP, and linking
- Recovery targets and restore procedure — job-scraper (Neon Free Tier)
- 13. Neon Database, Migration and Publish Command
- 2026-11-26 — GitHub Actions artifact restored into a fresh Neon branch
- secrets
- Example `neon.ts`
- Query plans and index usage — after remediation
- Security decisions — job-scraper (Neon Free Tier)
- env
- Reset from Parent
- Step 3: Fix
- publish_cli.py
- FilterSettings
- test_skill_guards.py
- E. Roadmap
- Monitoring
- Getting Started with Neon
- Neon Documentation
- Neon Infrastructure as Code
- ci.yml
- .from_env
- layout.tsx
- db
- with
- JobUpdate
- repos
- test_retention.py
- brief.py
- steps
- load_sources
- The `publish` command
- with
- ChecksumMismatch
- wave-3.md
- strip_transaction_control
- build_parser
- load
- mode

## God Nodes (most connected - your core abstractions)
1. `skill_dictionary` - 101 edges
2. `FakeAPIError` - 69 edges
3. `StorageError` - 56 edges
4. `GoogleSheetsStorage` - 54 edges
5. `FakeWorksheet` - 46 edges
6. `make_job()` - 45 edges
7. `SQLiteStorage` - 44 edges
8. `HttpClient` - 42 edges
9. `Storage` - 40 edges
10. `ConfigError` - 40 edges

## Surprising Connections (you probably didn't know these)
- `What I could not see (please check)` --references--> `Storage`  [INFERRED]
  docs/PUBLISH-INTEGRATION.md → src/jobscraper/storage/base.py
- `Task 17: Constrain `match_score` and `application_status`` --references--> `GuardError`  [INFERRED]
  docs/superpowers/plans/2026-10-29-postgresql-audit-remediation.md → src/jobscraper/publish.py
- `B3. Config-only additions` --references--> `WeWorkRemotelyCategoriesAdapter`  [INFERRED]
  docs/adding-job-boards-and-filters.md → src/jobscraper/scrapers/weworkremotely.py
- `Failure handling` --references--> `StorageError`  [INFERRED]
  docs/07-reliability-and-monitoring.md → src/jobscraper/utils/errors.py
- `Violation 6 — `src/jobscraper/notifications/telegram.py:43`` --references--> `TelegramNotifier`  [INFERRED]
  .agents/tasks/pr-violations-investigation/report.md → src/jobscraper/notifications/telegram.py

## Import Cycles
- None detected.

## Communities (247 total, 28 thin omitted)

### Community 0 - "test_notifications.py"
Cohesion: 0.18
Nodes (23): applied(), due_ids(), row(), test_detailed_report_only_when_a_source_has_problems(), test_empty_digest_only_in_the_morning_or_when_something_is_wrong(), test_follow_up_is_seven_days_after_applied_unless_overridden(), test_follow_up_reminded_once_per_due_date(), test_follow_up_section_text() (+15 more)

### Community 1 - "test_matching.py"
Cohesion: 0.17
Nodes (31): factor(), job(), test_action_apply_now_when_deadline_close(), test_bonus_in_a_sentence_is_not_a_heading(), test_breakdown_is_json_serialisable_and_versioned(), test_brief_renders_from_stored_row(), test_experience_points(), test_filters_exclude() (+23 more)

### Community 2 - "models/__init__.py"
Cohesion: 0.07
Nodes (26): Not changed, and why, build_checklist(), build_explanation(), Explanation, recommended_action(), transferable_strengths(), SkillsMatch, JobSkills (+18 more)

### Community 3 - "ConfigError"
Cohesion: 0.10
Nodes (26): Violation 10 — `config/profiles.yaml:38`, Violation 11 — `src/jobscraper/profiles.py:51`, Violation 13 — `src/jobscraper/profiles.py:180`, Q1 — Backend Profile Definition: Are Both Profiles Marked Active?, ConfigError, _check_unique(), enabled_profiles(), _entry() (+18 more)

### Community 4 - "source_check.py"
Cohesion: 0.08
Nodes (11): gate_reason(), SourceConfig, SourcesFile, default_client_factory(), _run_one(), Adapter, clear_registry_for_tests(), get_adapter_class() (+3 more)

### Community 5 - "HttpClient"
Cohesion: 0.06
Nodes (17): Rules every adapter follows, JobicyAdapter, BlockedError, FetchError, NotFoundError, RateLimitedError, ResponseTooLargeError, RobotsDisallowedError (+9 more)

### Community 6 - "sqlite.py"
Cohesion: 0.12
Nodes (10): ExcludedRecord, SourceRun, StoredJob, excluded_to_row(), _int(), _parse_dt(), row_to_source_run(), row_to_stored() (+2 more)

### Community 8 - "Worksheet"
Cohesion: 0.12
Nodes (4): With TanStack DB collections, delete(), rewrite(), Worksheet

### Community 9 - "Managed Better Auth: implement login"
Cohesion: 0.08
Nodes (23): Auth emails, Cross-subdomain vs bearer JWT, Data API identity, Environment, Managed Better Auth: implement login, Next.js, Organization invitations, Packages (+15 more)

### Community 10 - "PostgreSQL Audit Remediation Implementation Plan"
Cohesion: 0.07
Nodes (29): Global Constraints, PostgreSQL Audit Remediation Implementation Plan, Review Focus, Rollback notes, Sequencing and independence, Task 11: Freshness, size, and branch-cap health checks, Task 12: A migration runner that records checksums, Task 13: Run migrations and integration tests in CI (+21 more)

### Community 11 - "test_db_dump.py"
Cohesion: 0.14
Nodes (31): DB Audit W1 — Secret Scanning, Preview Sweep, Weekly Verified Backup Implementation Plan, Dependency gate: Wave 0 is only partially complete, Execution handoff, File Structure, Global Constraints, Review Focus, Self-review, Task 1: Enforce secret scanning in CI (issue task 6) (+23 more)

### Community 12 - "Lakebase Postgres Branching"
Cohesion: 0.08
Nodes (25): Beta Support Guidance (Mandatory), Branch Type Decision, Branching in CI/CD, CLI usage, Console and API usage, Create a Normal Branch (Preferred for Real-Data Migration Testing), Create a Schema-Only Branch (Beta, Sensitive Data), Example 1: Migration testing with realistic data (+17 more)

### Community 13 - "Part B. Other job boards"
Cohesion: 0.13
Nodes (14): 0. Quick answers, Adding Job Boards and Job Filters, B10. Common mistakes, B1. What can be added, B2. What you can add, and what it takes, B3. Config-only additions, B4. The permission check (the "source gate"), B5. Get a sample before you write anything (+6 more)

### Community 14 - "digest.py"
Cohesion: 0.14
Nodes (20): Batch, build_digest(), clean(), Digest, DigestConfig, due_follow_ups(), format_follow_ups(), format_job() (+12 more)

### Community 15 - "package.json"
Cohesion: 0.06
Nodes (42): dependencies, @neondatabase/serverless@1.0.1, next@^16.4.1, pg@^8.23.1, react@19.1.0, react-dom@19.1.0, server-only@0.0.1, devDependencies (+34 more)

### Community 16 - "skill_dictionary"
Cohesion: 0.02
Nodes (101): skill_dictionary, administrative coordination, ai tools, airtable, api, asana, automation, azure (+93 more)

### Community 17 - "Installation & Setup Guide"
Cohesion: 0.08
Nodes (22): 1. Find your Source IDs, 1. Using a Virtual Environment (Highly Recommended), 2. Installing Dependencies, 2. Run a Single Source, 3. Configuration, 3. How to Verify the Data, 🛠 Detailed Setup Steps, Installation & Setup Guide (+14 more)

### Community 18 - "health.py"
Cohesion: 0.11
Nodes (30): alert_text(), _by_source(), evaluate_health(), Finding, format_health_table(), HealthSettings, needs_attention(), non_ok_streak() (+22 more)

### Community 19 - "servers"
Cohesion: 0.20
Nodes (9): mcp, servers, type, url, $schema, neon, vercel, type (+1 more)

### Community 20 - "test_workflows.py"
Cohesion: 0.08
Nodes (39): Decisions to confirm, Expect these on the first CI run, Healthchecks.io (dead-man's switch), Phase 6 notes: scheduling on GitHub Actions, Secrets (Settings, Secrets and variables, Actions), Two things you must do before the first run, Verification (doc 10), What the workflow does (+31 more)

### Community 21 - "test_phase3.py"
Cohesion: 0.16
Nodes (11): register(), split_title(), WeWorkRemotelyAdapter, WeWorkRemotelyCategoriesAdapter, test_jobicy_fetch_and_map(), test_split_title(), test_three_sources_merge_across_boards_and_second_run_adds_nothing(), test_weworkremotely_categories_reads_every_configured_feed() (+3 more)

### Community 22 - "test_verify_vercel_project.py"
Cohesion: 0.12
Nodes (41): _EnvHandler, FlatEnvList, make_app(), preview_env_vars(), preview_secrets_env(), project(), run(), run_env() (+33 more)

### Community 23 - "skill_dictionary"
Cohesion: 0.05
Nodes (40): common_tools, filters, max_age_days, industry_keywords, banking, bpo, fmcg, healthcare (+32 more)

### Community 24 - "Neon"
Cohesion: 0.14
Nodes (14): Architecture: How to Use Neon, Backend Primitives, Branch-First Dev Flow, Checkout, `neon.ts`, and local env files, Choosing the Right Skill, Convert an app onto Neon, Installing and Updating Skills, Manage Neon Resources (+6 more)

### Community 25 - "test_storage.py"
Cohesion: 0.11
Nodes (14): FakeSpreadsheet, FakeWorksheet, read_cell(), storage(), test_delete_re_resolves_rows_when_a_retry_follows_a_reorder(), test_job_to_row_escapes_formulas_and_sets_status(), test_persist_recovers_after_one_failure(), test_persist_retries_then_saves_locally() (+6 more)

### Community 26 - "weworkremotely.py"
Cohesion: 0.06
Nodes (28): B6. Write the adapter, Filling in a Job, Helpers you can import, What each part does, RawJob, clean_str(), html_to_text(), parse_date() (+20 more)

### Community 27 - "cli.py"
Cohesion: 0.10
Nodes (29): build_storage(), cmd_brief(), cmd_calibrate(), cmd_cleanup(), cmd_dashboard(), cmd_health(), cmd_publish(), cmd_recover() (+21 more)

### Community 28 - "make_job"
Cohesion: 0.17
Nodes (16): later(), make_job(), run(), test_cross_source_fingerprint_merges_and_prefers_employer_domain(), test_different_location_scope_is_not_a_duplicate(), test_format_salary(), test_near_duplicate_needs_similar_title_and_description(), test_normalize_company() (+8 more)

### Community 29 - "TelegramNotifier"
Cohesion: 0.15
Nodes (6): cmd_notify_test(), _describe(), _Permanent, TelegramNotifier, NotificationError, test_telegram_config_errors_and_repr()

### Community 30 - "Neon Functions"
Cohesion: 0.09
Nodes (22): Application instrumentation, Architecture: Where Functions Fit, Availability, Built-in branch logs, Connecting to Postgres, Develop Locally and Deploy, Environment Variables, Function Triggers (+14 more)

### Community 31 - "4. Step-by-step installation"
Cohesion: 0.15
Nodes (13): 4.0 What you need first, 4.10 Put it on GitHub (this is what makes it automatic), 4.11 Build the dashboard, 4.1 Get the code, 4.2 Local environment, 4.3 Telegram bot, 4.4 Google Sheet and service account, 4.5 Configure (+5 more)

### Community 32 - "filters.ts"
Cohesion: 0.13
Nodes (25): FilterDisclosure(), FilterPanel(), Opt, Select(), activeFilterCount(), clamp(), clampLimit(), DEFAULT_TIERS (+17 more)

### Community 33 - "test_publish.py"
Cohesion: 0.14
Nodes (27): dropped(), make_row(), one(), test_age_rule_and_keep_statuses(), test_bad_first_seen_dropped(), test_bad_urls_dropped(), test_booleans(), test_breakdown_invalid_still_publishes() (+19 more)

### Community 34 - "skill_dictionary"
Cohesion: 0.05
Nodes (40): common_tools, filters, max_age_days, industry_keywords, banking, bpo, fmcg, healthcare (+32 more)

### Community 35 - "02. Source Catalog"
Cohesion: 0.18
Nodes (11): 02. Source Catalog, Query set, Source gate, Sources that need a key, Tier A. Public APIs and feeds, no key, Tier B. Free key required, Tier C. Employer job endpoints (structured, public), Tier D. Kenyan job boards (permission-dependent) (+3 more)

### Community 36 - "03. Legal and Responsible Use"
Cohesion: 0.18
Nodes (11): 03. Legal and Responsible Use, Authentication and sessions, Copyright and attribution, If a source objects, Permission matrix, Personal data, Politeness, Pre-launch checklist (+3 more)

### Community 37 - "04. Architecture"
Cohesion: 0.18
Nodes (10): 04. Architecture, Adapter contract, CLI, Configuration precedence, Digest format, Overview, Repo layout, Run flow (+2 more)

### Community 38 - "10. Development Plan"
Cohesion: 0.18
Nodes (11): 10. Development Plan, Definition of done (v1), Phase 1. Requirements and source research (current), Phase 2. Prototype with 1 to 2 permitted sources, Phase 3. Normalization, deduplication, more sources, Phase 4. Matching and scoring, Phase 5. Notifications, Phase 6. Scheduling (+3 more)

### Community 39 - "11. What each phase handled"
Cohesion: 0.18
Nodes (11): 11. What each phase handled, Open items carried forward, Phase 1: Requirements and source research, Phase 2: Prototype with the safest sources, Phase 3: Normalization, duplicates, storage, more sources, Phase 4: Matching and scoring, Phase 5: Notifications, Phase 6: Scheduling on GitHub Actions (+3 more)

### Community 40 - "pipeline.py"
Cohesion: 0.16
Nodes (8): Phase 4 notes: matching and scoring, dedupe_jobs(), persist(), process_jobs(), recover_unsaved(), RecoverResult, save_unsaved(), DedupeOutcome

### Community 42 - "Phase 7 notes: monitoring and reliability hardening"
Cohesion: 0.20
Nodes (9): Decisions to confirm, Doc 08 pre-deployment checklist, New commands, Phase 7 notes: monitoring and reliability hardening, Retention (runs once a day, on the morning run, or by hand), Suggested changes to the runbook (doc 12), Testing status, honestly, This replaces the synthetic fixtures (+1 more)

### Community 43 - "env"
Cohesion: 0.09
Nodes (22): ADZUNA_APP_ID, ADZUNA_APP_KEY, CAREERJET_AFFID, FORCE, GOOGLE_SERVICE_ACCOUNT_JSON_B64, GOOGLE_SHEET_ID_JULIET, GOOGLE_SHEET_ID_JUMALAW98, HEALTHCHECK_URL (+14 more)

### Community 44 - "00. Product Requirements Document (PRD)"
Cohesion: 0.22
Nodes (8): 00. Product Requirements Document (PRD), Decisions log, Goals, Non-goals, Open items, Owner profile (summary, no personal identifiers), Purpose, Success criteria

### Community 45 - "1. Functional Requirements"
Cohesion: 0.22
Nodes (8): 01. Requirements & Acceptance Criteria, 1.1 Data Acquisition, 1.2 Processing Pipeline, 1.3 Matching & Scoring, 1.4 Storage & Notification, 1. Functional Requirements, 2. Non-Functional Requirements, 3. Acceptance Criteria (Definition of Done)

### Community 46 - "06. Matching and Scoring"
Cohesion: 0.22
Nodes (8): 06. Matching and Scoring, Calibration and versioning, Gaps and recommendations, Known limitations, Skills extraction (v1, no machine learning), Step 1. Hard filters (before scoring), Step 2. Score (100 points), Worked examples (using the current profile)

### Community 47 - "09. Scheduling and Setup"
Cohesion: 0.20
Nodes (10): 09. Scheduling and Setup, Account status (1 Oct 2026), Cost, Deploy secrets (Vercel and Neon), Options compared, Schedule, Secrets, Setup guide (+2 more)

### Community 48 - "web"
Cohesion: 0.06
Nodes (32): context, dockerfile, condition, container_name, environment, healthcheck, image, ports (+24 more)

### Community 49 - "main"
Cohesion: 0.29
Nodes (3): main(), pin_text(), resolve()

### Community 50 - "Job Scraper: Complete Guide"
Cohesion: 0.25
Nodes (7): 10. Troubleshooting, 1. What this is, and an honest status, 2. How the pieces connect, 3. Keys and secrets, 6. Tools and libraries used, 9. Command reference and exit codes, Job Scraper: Complete Guide

### Community 51 - "Looker Studio dashboard"
Cohesion: 0.25
Nodes (7): How the data gets there, Looker Studio dashboard, Step 1: create one data source per tab, Step 2: check the field types, Step 3: calculated fields (in the `Dash_Jobs` data source), Step 4: build the pages, Troubleshooting

### Community 52 - "Phase 8 notes: Looker Studio dashboard"
Cohesion: 0.25
Nodes (7): Decisions to confirm, Phase 8 notes: Looker Studio dashboard, Privacy, Setup (once), Still optional (not built), What I could and could not do, What was verified, and what was not

### Community 53 - "normalize_job"
Cohesion: 0.19
Nodes (8): How a run works now, Per-profile sources, normalize_job(), employer_domain(), _host_in(), host_of(), url_rank(), test_normalize_job_is_idempotent()

### Community 54 - "07. Reliability and Monitoring"
Cohesion: 0.29
Nodes (6): 07. Reliability and Monitoring, Failure handling, Logging, Per-source status, Run report (sent to Telegram and stored in the Runs tab), Testing strategy

### Community 55 - "google_sheets.py"
Cohesion: 0.09
Nodes (10): csv_value(), sheet_serial(), sheet_value(), col_letter(), write(), job_to_row(), safe_cell(), test_sheet_and_csv_values() (+2 more)

### Community 56 - "sources"
Cohesion: 0.07
Nodes (29): boards, enabled, status, terms_url, enabled, max_pages, page_size, status (+21 more)

### Community 57 - "05. Data Model"
Cohesion: 0.33
Nodes (5): 05. Data Model, Deduplication, Google Sheet layout, Job record, Normalization notes

### Community 58 - "7. How one run works, and what is stored where"
Cohesion: 0.33
Nodes (6): 7.1 The steps of a run, 7.2 Your Google Sheet, 7.3 Hard filters (a job that fails is excluded and logged), 7.4 Scoring (100 points, every point has a reason), 7.5 What you receive, 7. How one run works, and what is stored where

### Community 59 - "test_cli_run.py"
Cohesion: 0.11
Nodes (17): SQLiteStorage, env(), mock_sources(), run_cli(), test_a_broken_source_is_recorded_and_the_run_still_succeeds(), test_a_profile_allowlist_drives_the_fetch_set(), test_cleanup_health_and_recover_commands(), test_dry_run_touches_no_storage() (+9 more)

### Community 60 - "8. Running it day to day"
Cohesion: 0.40
Nodes (5): 8. Running it day to day, Common jobs, Daily (about 5 minutes), Weekly (about 15 minutes), What an alert means and what to do

### Community 61 - "load_fixture"
Cohesion: 0.17
Nodes (18): run_sources(), RunOutcome, load_fixture(), factory(), test_a_missing_key_skips_the_source_without_failing_the_run(), test_every_failure_mode_at_once(), test_healthy_runs_leave_no_samples(), test_one_broken_source_never_stops_the_others() (+10 more)

### Community 62 - "test_neon_branch_sweep.py"
Cohesion: 0.06
Nodes (51): Task 2: Write the preview-branch sweep (issue task 7, script half), branch(), neon_api(), _NeonHandler, run(), stamp(), test_a_future_timestamp_is_kept_not_treated_as_ancient(), test_a_non_boolean_default_flag_aborts_without_deleting() (+43 more)

### Community 63 - "digest"
Cohesion: 0.08
Nodes (25): digest, body_limit, empty_digest_before_hour_eat, follow_up_days, jobs_per_message, max_follow_ups, max_jobs, max_potential (+17 more)

### Community 64 - "re"
Cohesion: 0.14
Nodes (8): capture_logs(), stop(), test_a_fake_api_key_never_appears_in_logs_or_errors(), test_a_fake_telegram_token_never_appears_in_logs_or_errors(), test_no_bare_except_and_every_http_client_has_a_timeout(), test_no_dangerous_constructs_in_source(), test_print_is_only_used_by_the_cli(), test_redaction_catches_a_token_pasted_into_a_message()

### Community 65 - "test_retention.py"
Cohesion: 0.14
Nodes (13): _older_than(), plan_retention(), RetentionPlan, RetentionSettings, run_retention(), _build(), load_runtime_settings(), RuntimeSettings (+5 more)

### Community 66 - "5. The websites it reads"
Cohesion: 0.50
Nodes (4): 5.1 Working readers, 5.2 How politely it behaves, 5.3 Sites reviewed but not read, 5. The websites it reads

### Community 67 - "[id]/page.tsx"
Cohesion: 0.15
Nodes (30): dynamic, JobPage(), JobCard(), SkillLine(), ScoreBadge(), ScoreBar(), fmt(), ScoreBreakdown() (+22 more)

### Community 68 - "Scorer"
Cohesion: 0.28
Nodes (3): Factor, Scorer, test_salary_floor_comparison()

### Community 69 - "queries.ts"
Cohesion: 0.15
Nodes (15): Edits to the pages (not seen, so described), Filters, PAGE_SIZE, cachedOverview(), loadOverview(), OverviewData, buildListQuery(), JOB_COLUMNS (+7 more)

### Community 70 - "12. Quiz and FAQ"
Cohesion: 0.67
Nodes (3): 12. Quiz and FAQ, Question 1 (your question), Self-check quiz (click an answer line to reveal it)

### Community 71 - "jobscraper/dashboard.py"
Cohesion: 0.23
Nodes (15): What is verified from the real data, _breakdown(), build_dashboard(), build_from_storage(), _float(), _int(), _job_row(), _local_date() (+7 more)

### Community 73 - "himalayas"
Cohesion: 0.10
Nodes (20): boards, enabled, status, terms_url, enabled, max_pages, page_size, status (+12 more)

### Community 76 - "community/scoring.yaml"
Cohesion: 0.11
Nodes (17): common_tools, experience, manager_exceptions, filters, excluded_title_patterns, language_required_patterns, max_age_days, region_restricted_patterns (+9 more)

### Community 78 - "daily.yml"
Cohesion: 0.17
Nodes (7): concurrency, cancel-in-progress, group, name, permissions, contents, ci_run.sh script

### Community 84 - "Neon AI Gateway"
Cohesion: 0.12
Nodes (16): Availability, Build Agents with Mastra (Recommended), Build Agents with the Vercel AI SDK (Recommended), Enabling the gateway: plan and model access, Environment Variables, Further Reading, Generate Embeddings with the AI SDK, List Available Models at Runtime (`/v1/models`) (+8 more)

### Community 87 - "14. Frontend Dashboard"
Cohesion: 0.08
Nodes (25): 14. Frontend Dashboard, Apply button, Decisions (add to the log in doc 00), Display rules, End-to-end checklist (manual, before deploy), Environment variables, Filters and sorting, Folder layout (+17 more)

### Community 88 - "Lakebase Postgres"
Cohesion: 0.12
Nodes (17): Autoscaling, Branching, Computes, Connection Pooling, Egress Optimization, Free Plan Limits, Gotchas, Instant Restore (+9 more)

### Community 89 - "neon.py"
Cohesion: 0.13
Nodes (5): Task 10: Assert post-publish consistency and emit a machine-readable summary, _adapt(), NeonError, _safe(), test_prune_profiles_refuses_an_empty_keep_list()

### Community 90 - "Semantic Vector Search"
Cohesion: 0.18
Nodes (11): AI SDK (Recommended), Build the Index, Contents, Create the Extension, OpenAI SDK Alternative, Prepare Embeddings, Query, Semantic Vector Search (+3 more)

### Community 91 - "mode"
Cohesion: 0.15
Nodes (13): default, description, type, force, sources, on, schedule, workflow_dispatch (+5 more)

### Community 92 - "compilerOptions"
Cohesion: 0.10
Nodes (19): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+11 more)

### Community 93 - "run_publish"
Cohesion: 0.17
Nodes (21): run_publish(), PublishSettings, row(), test_a_collapsed_profile_is_blocked_but_the_other_still_publishes(), test_a_stale_run_skips_without_failing_or_overwriting(), test_a_state_read_failure_does_not_abort_later_profiles(), test_guard_compares_publishable_rows_with_the_injected_baseline(), test_guard_still_blocks_a_collapse_inside_the_age_window() (+13 more)

### Community 94 - "pytest"
Cohesion: 0.26
Nodes (17): test_adapter_still_understands_the_real_response(), test_429_not_retried_and_retry_after_capped(), test_gives_up_after_three_attempts(), test_host_outside_allowlist_rejected(), test_no_retry_statuses(), test_non_https_rejected(), test_oversize_response_rejected(), test_private_addresses_rejected() (+9 more)

### Community 95 - "publish.py"
Cohesion: 0.18
Nodes (10): _breakdown(), build_rows(), _date(), _names(), _or_none(), PublishPlan, _score(), _text() (+2 more)

### Community 96 - "dedupe.py"
Cohesion: 0.16
Nodes (7): normalize_company(), Deduper, _Entry, format_salary(), _stored_norm(), canonical_url(), test_canonical_url_ignores_tracking_fragment_slash_case()

### Community 97 - "JobFilters"
Cohesion: 0.11
Nodes (16): _build_segment_index(), _compile(), Exclusion, JobFilters, _keyword_regex(), _segment_for_pos(), _snippet(), community() (+8 more)

### Community 98 - "Postgres Egress Optimizer"
Cohesion: 0.12
Nodes (16): Application-side aggregation, Check if pg_stat_statements is available, Diagnostic queries, Further Reading, Handle empty stats, High-frequency queries on static data, Interpret the results, JOIN duplication (+8 more)

### Community 99 - "11. Coding Standards"
Cohesion: 0.18
Nodes (11): 11. Coding Standards, Configuration, Definition of done (per task), Error handling, Git workflow, Language and tooling, Logging, Naming and style (+3 more)

### Community 100 - "test_neon_integration.py"
Cohesion: 0.13
Nodes (23): NeonPublisher, count(), fresh_schema(), _hold_profile_lock(), insert(), _insert(), _publish(), rejects() (+15 more)

### Community 101 - "Neon publish: wiring it into the repo"
Cohesion: 0.22
Nodes (8): 1. Dependencies and config, 2. CLI glue (adapt names to your `cli.py`), 3. Workflow (`.github/workflows/daily.yml`), 4. Order of work, 5. Doc updates, Behavior notes, Neon publish: wiring it into the repo, What I could not see (please check)

### Community 102 - "GoogleSheetsStorage"
Cohesion: 0.13
Nodes (15): GoogleSheetsStorage, _run(), test_writing_dashboard_tabs_needs_the_spreadsheet_handle(), test_sheet_marks_rows_appended_in_the_same_run(), test_sheet_deletes_by_key_in_one_batched_request_and_keeps_other_rows(), test_appends_never_replay_a_5xx(), test_appends_retry_429_then_succeed(), test_delete_read_failures_use_a_single_retry_budget() (+7 more)

### Community 103 - "Neon Object Storage"
Cohesion: 0.12
Nodes (15): Architecture: Where Object Storage Fits, Availability, Built-in Branch Logs, CLI Bucket and Object Commands, Environment Variables, Further Reading, Neon Documentation, Neon Infrastructure as Code (`neon.ts`) (+7 more)

### Community 104 - "15. Multi-profile"
Cohesion: 0.18
Nodes (10): 15. Multi-profile, Dashboard without a login, Database migration, Decisions (add to the log in doc 00), Deferred, Files in this drop, Purpose, Rollout (+2 more)

### Community 105 - "React"
Cohesion: 0.25
Nodes (8): Changing query parameters, Handling errors, initialData, React, RealtimeProvider, refreshQuery, useLiveQuery, utils

### Community 106 - "Job dashboard (frontend)"
Cohesion: 0.33
Nodes (5): Before you trust it (O10), Job dashboard (frontend), Notes and decisions, Run locally (against local PostgreSQL), Structure

### Community 108 - "neon"
Cohesion: 0.15
Nodes (6): FakeNeonError, FakeStaleRunError, neon(), _baseline(), publish_state(), replace_jobs()

### Community 109 - "test_dashboard.py"
Cohesion: 0.14
Nodes (25): build(), FormatFailsOnceBook, job_row(), record(), sheets(), tab(), TabVanishesBeforeRetryBook, test_a_changed_layout_is_reformatted() (+17 more)

### Community 112 - "deploy.yml"
Cohesion: 0.18
Nodes (10): concurrency, cancel-in-progress, group, jobs, name, on, push, permissions (+2 more)

### Community 116 - "PostgresStorage"
Cohesion: 0.10
Nodes (3): __getattr__(), _connect(), PostgresStorage

### Community 117 - "name"
Cohesion: 0.17
Nodes (17): steps, steps, GITHUB_TOKEN, GITLEAKS_ENABLE_COMMENTS, lint, tests, runs-on, steps (+9 more)

### Community 118 - "Server-side rendering"
Cohesion: 0.13
Nodes (15): Contents, Create a `DbClient` per router, Define the collection, Examples, Keep row shapes identical, Keep secrets on the server, Open the connection in the browser, Render the initial rows straight away (+7 more)

### Community 119 - "fixture"
Cohesion: 0.33
Nodes (5): extractor(), filters(), profile(), scorer(), scoring()

### Community 120 - "steps"
Cohesion: 0.13
Nodes (14): description, name, runs, steps, using, name, run, shell (+6 more)

### Community 121 - "neon-postgres/SKILL.md"
Cohesion: 0.36
Nodes (4): Adapt the Hybrid Search, Hybrid Search, Rerank with Jev, RRF Example

### Community 122 - "env"
Cohesion: 0.06
Nodes (40): if, runs-on, steps, timeout-minutes, CONFIRM_DELETE, GH_TOKEN, GITHUB_REPOSITORY, NEON_API_KEY (+32 more)

### Community 123 - "app/page.tsx"
Cohesion: 0.13
Nodes (23): Q3 — Is There Any Filtering Logic That Would Hide a Profile?, Data access, dynamic, Home(), ORDER, OverviewStrip(), pageWindow(), Pagination() (+15 more)

### Community 124 - "Managing Lakebase Search with Drizzle"
Cohesion: 0.25
Nodes (8): BM25 Index, Config, Extensions, Generate and Store Embeddings, Managing Lakebase Search with Drizzle, Query, Schema, Tune Per Query

### Community 125 - "Claimable Neon"
Cohesion: 0.29
Nodes (6): Claim, Claimable Neon, If neon claim is missing, Path, With REST, With the CLI

### Community 126 - "verify_vercel_project.sh script"
Cohesion: 0.42
Nodes (8): check_build(), check_link(), check_preview_env(), check_preview_secrets(), check_secrets(), parse_error(), resolve_app_root(), verify_vercel_project.sh script

### Community 127 - "db.ts"
Cohesion: 0.26
Nodes (9): DatabaseConfigurationError, errorProperties(), getDatabaseUrl(), isRetryable(), NeonSql, query(), runQuery(), sleep() (+1 more)

### Community 129 - "env"
Cohesion: 0.40
Nodes (5): DASH_DEFAULT_PROFILE, DASH_PROFILE_LABELS, DATABASE_URL, DB_USE_PG, env

### Community 130 - "Full-Text Search with BM25 Ranking"
Cohesion: 0.33
Nodes (6): Full-Text Search with BM25 Ranking, Prepare and Index Text, Query and Interpret Scores, Set Parameters at Build Time or Per Query, Set the Candidate Limit, Use Prefilter Selectively

### Community 131 - "Setup Flow"
Cohesion: 0.33
Nodes (6): 1. Select the organization and project, 2. Get the connection string, 3. Pick the connection method and driver, 4. Set up the schema, Setup Flow, When to use pooled vs direct connections

### Community 132 - "Troubleshooting and Neon-Specific Performance"
Cohesion: 0.29
Nodes (7): Choose CLI or MCP, Inspect Neon Cache Behavior Per Query, Interpret Results Safely, Performance Workflow, Pick the Diagnostic, Postgres logs, Troubleshooting and Neon-Specific Performance

### Community 133 - "settings.py"
Cohesion: 0.10
Nodes (21): ProfileContext, ExperiencePoints, FreshnessPoints, IndustryPoints, _load(), load_profile(), load_scoring(), LocationPoints (+13 more)

### Community 134 - "Function Triggers"
Cohesion: 0.17
Nodes (12): CLI, Delivery payload, Fields, Function Triggers, Inheritance, Local `neon dev`, Logs, MCP backup (+4 more)

### Community 136 - "Optimistic mutations"
Cohesion: 0.17
Nodes (12): Automatic management of optimistic state, Calling the routes from the frontend, Contents, How optimistic mutations work, Optimistic mutations, Render the app, Returning the `txid` from your backend, Running example (+4 more)

### Community 137 - "Restore drill — first PITR restore of `neondb`"
Cohesion: 0.20
Nodes (10): Cleanup (blocked — outstanding production binding), Current state — production is still on the drill branch, Data verification, `finalize` — what went wrong, and why it matters, Preconditions measured at run time, Repeat cadence, Restore drill — first PITR restore of `neondb`, Stability check, and why it is not proof of read-only (+2 more)

### Community 141 - "Subscribing to queries"
Cohesion: 0.15
Nodes (13): Contents, Debug subscriptions, Fetch from a server function, Fetch from an API endpoint, Getting the query to subscribe to, Handle errors, Listen for changes, Log client diagnostics (+5 more)

### Community 142 - "Role verification — which role does the production dashboard authenticate as?"
Cohesion: 0.29
Nodes (7): Corroboration from role attributes and grants, Grant scope is wider on the drill branch (2026-11-26), How the evidence was obtained, Result, Result of the sampling, Role verification — which role does the production dashboard authenticate as?, Scope and re-sampling

### Community 143 - "steps"
Cohesion: 0.12
Nodes (16): environment, runs-on, steps, timeout-minutes, name, url, deploy-production, id (+8 more)

### Community 144 - "Defining queries"
Cohesion: 0.17
Nodes (12): Authorization, Contents, Defining queries, Exposing an endpoint, Exposing queries, Live authorization, Renewing sealed queries, Sealing authorized queries (+4 more)

### Community 145 - "config/profile.yaml"
Cohesion: 0.15
Nodes (12): avoided_industries, partial_skills, preferred_industries, salary_floor, skills, titles, potential, stretch (+4 more)

### Community 146 - "profile.example.yaml"
Cohesion: 0.15
Nodes (12): avoided_industries, partial_skills, preferred_industries, salary_floor, skills, titles, potential, stretch (+4 more)

### Community 147 - "Sentry (errors, logs, and traces)"
Cohesion: 0.20
Nodes (10): 1. Initialize before anything else, 2. Provide the DSN as a deploy-time secret, 3. Create the request span and catch route errors, 4. Errors are for failures; logs are for the story, 5. Trace the agent itself, Environment variables, Other Node integrations, Sentry error monitoring on Neon Functions (+2 more)

### Community 148 - "Neon Realtime"
Cohesion: 0.22
Nodes (9): Choose the Stack, Core Pattern, How It Works, More Docs, Neon Realtime, Optimistic Writes, Server-Side Rendering, Setup (+1 more)

### Community 149 - "FakeNotifier"
Cohesion: 0.14
Nodes (10): Notifier, SendResult, FakeNotifier, run_once(), stored(), test_a_failed_send_is_retried_next_run_without_repeating_the_delivered_part(), test_follow_up_reminders_are_marked_and_not_repeated(), test_marking_failure_is_reported() (+2 more)

### Community 150 - "create_db_audit_issues.sh"
Cohesion: 0.26
Nodes (11): BLOCKS, body_of(), DEPENDS_ON, die(), fm(), ISSUE_NUMBER, ISSUE_TITLE, link_list() (+3 more)

### Community 151 - "Production hardening for Neon Functions"
Cohesion: 0.22
Nodes (9): Choose the caller shape, Function Triggers only, Limit authenticated application work, Native URL, Preserve existing clients, Production hardening for Neon Functions, Public consumers through a Worker, Reject these (+1 more)

### Community 152 - "community/profile.yaml"
Cohesion: 0.15
Nodes (12): avoided_industries, partial_skills, preferred_industries, salary_floor, skills, titles, potential, stretch (+4 more)

### Community 153 - "Mastra agents with Mastra Studio observability"
Cohesion: 0.25
Nodes (8): 1. Define the agent against the Neon AI Gateway, 2. Wire observability to Mastra Studio, 3. Structured output through the gateway, 4. Create the Mastra project + token with the CLI, 5. Pass the creds via `neon.ts` (third-party env), 6. Verify, Further reading, Mastra agents with Mastra Studio observability

### Community 154 - "Shipping native binaries with a Function"
Cohesion: 0.25
Nodes (7): `bundler: "none"`: ship a prebuilt directory, Custom `bundler`: return the file map, `externalPackages`: npm packages with a Node addon, Shipping native binaries with a Function, Size limits, Standalone executables, The runtime a binary lands on

### Community 155 - "Server-sent events (SSE) on Neon Functions"
Cohesion: 0.25
Nodes (7): Caveats, Client, Minimal SSE endpoint (no framework), Push to every client, across isolates, Server-sent events (SSE) on Neon Functions, Wire format (just text), With Hono

### Community 156 - "neon-functions/SKILL.md"
Cohesion: 0.21
Nodes (6): Authenticating the server, MCP servers on Neon Functions, Option 1 — OAuth via the Better Auth MCP plugin (best for third-party clients), Option 2 — API key or session JWT via self-hosted Better Auth (simplest), Testing, The server

### Community 157 - "AI SDK agents on Neon Functions"
Cohesion: 0.29
Nodes (7): 1. Declare the gateway and the function, 2. The handler: stream a tool-calling agent, 3. Generate images and persist them, 4. Call it directly from the client (don't proxy the stream), 5. Run and deploy, AI SDK agents on Neon Functions, Further reading

### Community 158 - "breakdown.ts"
Cohesion: 0.20
Nodes (10): Factor, FACTOR_ORDER, factorFrom(), isObj(), LABELS, num(), parseBreakdown(), strList() (+2 more)

### Community 159 - "deploy-preview"
Cohesion: 0.15
Nodes (13): env, environment, if, runs-on, timeout-minutes, DASH_DEFAULT_PROFILE, DASH_PROFILE_LABELS, DB_USE_PG (+5 more)

### Community 161 - "Defining live queries"
Cohesion: 0.33
Nodes (6): Defining live queries, Parameter types, Query parameters, Table requirements, Using a query builder or ORM, Using raw SQL

### Community 162 - "WebSocket Servers"
Cohesion: 0.50
Nodes (4): Client must reconnect, Fan-out across isolates (do not skip this), Heartbeat (keep the socket alive), WebSocket Servers

### Community 163 - "neon_preview_branch.sh"
Cohesion: 0.60
Nodes (4): delete(), find_branch(), neon_preview_branch.sh script, verify()

### Community 164 - "FakeAPIError"
Cohesion: 0.05
Nodes (63): JsonFormatter, RedactionFilter, call_with_retry(), _cause(), _clip(), _delay(), describe_sheets_error(), _error_reasons() (+55 more)

### Community 165 - "Profile Switch Visibility Investigation Report"
Cohesion: 0.22
Nodes (8): Conclusions, Evidence Summary, Profile Switch Visibility Investigation Report, Q2 — Frontend Profile Switcher: Which Component Renders It?, Q4 — Are Both Profiles Present in the Data Source the Dashboard Consumes?, Q5 — Is There Any Frontend State That Gates Which Profiles Are Shown?, Recommendations (No Code Changes Needed), Summary Answer

### Community 166 - "env"
Cohesion: 0.50
Nodes (4): env, VERCEL_ORG_ID, VERCEL_PROJECT_ID, VERCEL_TOKEN

### Community 167 - "test_source_check.py"
Cohesion: 0.19
Nodes (14): format_check(), sanitize_fixture(), save_fixture(), _scrub(), factory(), test_empty_and_unparseable_responses_are_failures(), test_feed_fixture_keeps_header_and_five_items(), test_healthy_source_reports_counts_and_samples() (+6 more)

### Community 168 - "preview.yml"
Cohesion: 0.17
Nodes (11): concurrency, cancel-in-progress, group, jobs, name, on, pull_request, permissions (+3 more)

### Community 169 - "test_adapters.py"
Cohesion: 0.21
Nodes (16): `parseTriggerDelivery` (both types), _board_entries(), GreenhouseAdapter, HimalayasAdapter, SchemaError, map_all(), test_excerpt_zero_stores_nothing_but_keeps_scoring_text(), test_greenhouse_blocked_stops_source() (+8 more)

### Community 170 - "PostgreSQL Audit — job-scraper (Neon Free Tier)"
Cohesion: 0.20
Nodes (10): A. Executive summary, B. Application and database context, Branch and endpoint re-check — 2026-12-07, C. Six-pillar matrix, F. Neon Free implementation plan, G. Verification checklist, H. Final recommendations, I. Limitations and unverified items (+2 more)

### Community 171 - "Security"
Cohesion: 0.22
Nodes (9): SEC-01 — The dashboard's database role is verified, SEC-02 — No row-level security, SEC-03 — Database accepts public connections; no network restriction available on Free, SEC-04 — `ssl=off` on the compute node is expected, not a finding, SEC-05 — No statement, lock, or idle-in-transaction policy for application roles, SEC-06 — Secret scanning is configured but not enforced, SEC-07 — Publisher secret is correctly scoped, SEC-08 — No credential rotation or inventory record (+1 more)

### Community 172 - "_run"
Cohesion: 0.19
Nodes (10): Tasks, _accept(), _applied(), _backfill(), Migration, _mismatches(), pending(), _require_string_setting() (+2 more)

### Community 173 - "cli.sh"
Cohesion: 0.46
Nodes (7): download(), download_cli(), download_file(), get_latest_version(), get_version_from_yaml(), handle_rate_limit(), cli.sh script

### Community 174 - "wave-0.md"
Cohesion: 0.25
Nodes (7): Acceptance criteria, Dependencies, Goal, Human in the loop, Notes, Spec, Tasks

### Community 175 - "wave-1.md"
Cohesion: 0.20
Nodes (9): Acceptance criteria, Dependencies, Goal, Human in the loop, Notes, Spec, Status as of 2026-11-06, Status as of 2026-11-26 (+1 more)

### Community 176 - "wave-2.md"
Cohesion: 0.25
Nodes (7): Acceptance criteria, Dependencies, Goal, Human in the loop, Notes, Spec, Tasks

### Community 177 - "parse_user_date"
Cohesion: 0.14
Nodes (9): Column mapping (34 Sheet columns), Not pushed (10 Sheet columns), Pushed to Neon (22 Sheet columns plus 3 derived or added), select_jobs(), parse_timestamp(), parse_user_date(), test_parse_user_date(), test_rows_that_are_not_notified() (+1 more)

### Community 178 - "wave-4.md"
Cohesion: 0.25
Nodes (7): Acceptance criteria, Dependencies, Goal, Human in the loop, Notes, Spec, Tasks

### Community 179 - "wave-5.md"
Cohesion: 0.22
Nodes (8): Acceptance criteria, Dependencies, Goal, Human in the loop, Notes, Pending operator actions, Spec, Tasks

### Community 180 - "test_migrate.py"
Cohesion: 0.06
Nodes (37): applied(), runner(), test_accept_checksums_does_not_raise(), test_accept_checksums_does_not_reach_past_to(), test_applies_from_zero_then_is_a_no_op(), test_backfills_checksums_for_a_legacy_schema(), test_checksum_mismatch_is_reported(), test_dry_run_reports_without_touching_the_database() (+29 more)

### Community 181 - "D. Detailed findings"
Cohesion: 0.33
Nodes (6): Backups and recovery, BAK-01 — No automated backup schedule on Free tier, BAK-02 — First restore drill completed; teardown outstanding, BAK-03 — No documented RPO/RTO, BAK-04 — Branch inventory is drifting toward the Free-tier cap, D. Detailed findings

### Community 182 - "Integrity"
Cohesion: 0.33
Nodes (6): INT-01 — Concurrent publishes can leave stale rows, INT-02 — No referential link between `publish_meta` and `jobs`, INT-03 — Value domains are only partly constrained, INT-04 — Publish transaction and destructive guards are solid, INT-05 — Retention boundaries are correct but data-dependent, Integrity

### Community 183 - "Migrations"
Cohesion: 0.33
Nodes (6): MIG-01 — Migrations are applied manually, without a runner, MIG-02 — No checksums and no drift detection, MIG-03 — No down migrations or rollback plan, MIG-04 — No migration test in CI, MIG-05 — Migration history and privileges are consistent, Migrations

### Community 184 - "Performance"
Cohesion: 0.33
Nodes (6): PERF-01 — Three indexes have never been used, PERF-02 — No query-level performance visibility, PERF-03 — `publish_meta` has never been vacuumed or analyzed, PERF-04 — `OFFSET` pagination has a hard ceiling, PERF-05 — Dashboard connection reuse is bounded and appropriate, Performance

### Community 186 - "08. Security"
Cohesion: 0.33
Nodes (5): 08. Security, Assets to protect, Pre-deployment checklist, Secret scanning, Threats and controls

### Community 187 - "PR Violations Investigation Report"
Cohesion: 0.12
Nodes (16): Most critical (P1 — blocks correct operation), Most insidious (silent wrong behavior), PR Violations Investigation Report, Summary of Findings, Violation 12 — `src/jobscraper/profiles.py:118`, Violation 14 — `docs/15-multi-profile.md:58`, Violation 15 — `migrations/003_profile.sql:14`, Violation 1 — `docs/09-scheduling-and-setup.md:32` (+8 more)

### Community 189 - "profiles"
Cohesion: 0.18
Nodes (10): profiles, chat_id_env, digest_title, enabled, id, label, profile, scoring (+2 more)

### Community 190 - "test_db_health.py"
Cohesion: 0.05
Nodes (45): check(), publisher_env(), test_a_missing_branch_count_skips_that_check(), test_a_missing_compute_figure_skips_that_check(), test_a_missing_egress_figure_skips_that_check(), test_age_exactly_at_the_limit_is_not_stale(), test_age_just_past_the_limit_is_stale(), test_api_configuration_must_be_all_or_nothing() (+37 more)

### Community 191 - "steps"
Cohesion: 0.18
Nodes (11): steps, id, if, name, run, uses, with, cache (+3 more)

### Community 192 - "industry_keywords"
Cohesion: 0.22
Nodes (9): industry_keywords, banking, bpo, education, fmcg, healthcare, ngo, saas (+1 more)

### Community 193 - "with"
Cohesion: 0.06
Nodes (30): if, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, DUMP_DIR (+22 more)

### Community 194 - "postgres"
Cohesion: 0.22
Nodes (9): services, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, env, image, options, ports (+1 more)

### Community 195 - "Lakebase Postgres Branching"
Cohesion: 0.10
Nodes (19): Beta Support Guidance (Mandatory), Branch Type Decision, Branching in CI/CD, Create a Normal Branch (Preferred for Real-Data Migration Testing), Create a Schema-Only Branch (Beta, Sensitive Data), Example 1: Migration testing with realistic data, Example 2: Sensitive data development workflow, Examples (+11 more)

### Community 196 - "migrate.py"
Cohesion: 0.18
Nodes (8): _connect(), _dsn_host(), find_string_setting_change(), find_transaction_control(), main(), _Statement, _statement_end(), _statements()

### Community 197 - "check_guard"
Cohesion: 0.16
Nodes (13): Residual risks accepted, Verification log — PostgreSQL audit (job-scraper), check_guard(), _publish_guard(), guard(), GuardError, test_tampered_migration_exits_3_then_accept_checksums_exits_0(), test_guard_allows_exactly_half() (+5 more)

### Community 198 - "Client-side reactivity"
Cohesion: 0.25
Nodes (8): Client-side reactivity, Contents, Create the collection, Manage optimistic state, Other frameworks, Query the collection, Seal a broader query, TanStack DB

### Community 199 - "csv"
Cohesion: 0.17
Nodes (6): write_csv_dir(), read_labels(), select_for_labeling(), write_label_sheet(), write_csv(), test_calibration_export_and_report()

### Community 200 - "conftest.py"
Cohesion: 0.18
Nodes (8): Define and Seal Queries, _fast_retries(), make_client(), factory(), now(), Sleeper, sleeper(), source_config()

### Community 201 - "Timeout baseline — role ceilings for `jobs_reader` and `jobs_publisher`"
Cohesion: 0.15
Nodes (12): Caveats, Live enforcement check — 2026-12-07, Live measurement and sign-off (operator checklist), Local dry run — 2026-12-07 (not the live number), Local enforcement check — 2026-12-07, Measurement procedure, Provisional ceilings, Publisher ceiling (+4 more)

### Community 202 - "updates"
Cohesion: 0.25
Nodes (7): interval, updates, directory, open-pull-requests-limit, package-ecosystem, schedule, version

### Community 203 - "db_health.py"
Cohesion: 0.10
Nodes (12): _branch_count(), check(), _exit_code(), _fetch_api_readings(), _get_json(), main(), _parse_args(), _project_usage() (+4 more)

### Community 204 - "jobs"
Cohesion: 0.25
Nodes (8): runs-on, timeout-minutes, jobs, audit, types, runs-on, steps, timeout-minutes

### Community 205 - "Postgres Egress Optimizer"
Cohesion: 0.18
Nodes (10): Check if pg_stat_statements is available, Diagnostic queries, Further Reading, Handle empty stats, Interpret the results, Neon Infrastructure as Code (`neon.ts`), Postgres Egress Optimizer, Step 1: Diagnose (+2 more)

### Community 206 - "steps"
Cohesion: 0.29
Nodes (7): run, defaults, runs-on, steps, timeout-minutes, frontend, working-directory

### Community 207 - "neon/SKILL.md"
Cohesion: 0.20
Nodes (5): Auth, Branch-first dev flow in depth, How checkout composes with neon.ts, Opting out of local env vars, Small static pages on a `public_read` bucket

### Community 208 - "Getting started with Neon: skills, CLI, MCP, and linking"
Cohesion: 0.20
Nodes (10): 1. Install the Neon CLI, 2. Install the Neon MCP Server, 3. Install Neon Agent Skills, 4. Link Your Project and Get Started, Bootstrap a New Project, Combined setup: `neon init`, Getting started with Neon: skills, CLI, MCP, and linking, Installing the Right Skill (+2 more)

### Community 209 - "Recovery targets and restore procedure — job-scraper (Neon Free Tier)"
Cohesion: 0.20
Nodes (10): 1. Recovery targets, 2.1 Point-in-time restore (within the 6-hour window), 2.2 Restore from the weekly dump (older than 6 hours), 2.3 Teardown of the outstanding Wave 0 drill, 2. Restore procedures, 3. Credential rotation runbook (four steps), 4. Residual risks accepted here, Accepted data loss per profile (+2 more)

### Community 210 - "13. Neon Database, Migration and Publish Command"
Cohesion: 0.12
Nodes (15): 13. Neon Database, Migration and Publish Command, Decisions (add to the log in doc 00), Free-tier assessment (verified 10 Oct 2026), Integration tests, Local-first order of work, Manual verification, Migration procedure, `migrations/001_init.sql` (+7 more)

### Community 211 - "2026-11-26 — GitHub Actions artifact restored into a fresh Neon branch"
Cohesion: 0.25
Nodes (8): 2026-11-06 — local dump/restore round trip, 2026-11-26 — GitHub Actions artifact restored into a fresh Neon branch, Cleanup, Parity: restored branch vs live `drill/2026-11-02`, Recovery baseline — dump and restore evidence, The restore target was genuinely empty, What this does not prove, Where the artifact came from

### Community 212 - "secrets"
Cohesion: 0.29
Nodes (7): secrets, permissions, contents, pull-requests, permissions, runs-on, timeout-minutes

### Community 213 - "Example `neon.ts`"
Cohesion: 0.29
Nodes (6): Branch configuration, Example `neon.ts`, Function env and `neon deploy`, `neon.ts` in depth, Provision services with neon config, Type-safe config: invalid setups don't compile

### Community 214 - "Query plans and index usage — after remediation"
Cohesion: 0.29
Nodes (7): 1. List page — `sort=score`, no filters, 2. Count for the same filter set, 3. Full-text search — `q=engineer`, 4. Deadline sort (the other sort allowlist entry), 5. Index usage at capture time, 6. Validity and revisit, Query plans and index usage — after remediation

### Community 215 - "Security decisions — job-scraper (Neon Free Tier)"
Cohesion: 0.29
Nodes (7): 1. No row-level security (SEC-02) — accepted, 2. No network allowlisting (SEC-03) — accepted, plan-limited, 3. `ssl = off` on the compute node (SEC-04) — correct, not a finding, 4. No foreign key between `publish_meta` and `jobs` (INT-02) — accepted, 5. Database role split (SEC-01, SEC-07) — implemented, 6. Accepted risks recorded, not defects, Security decisions — job-scraper (Neon Free Tier)

### Community 216 - "env"
Cohesion: 0.29
Nodes (7): BRANCH_NAME, DEPLOYMENT_URL, NEON_API_KEY, NEON_BRANCH_NAME, NEON_PROJECT_ID, VERCEL_TOKEN, env

### Community 217 - "Reset from Parent"
Cohesion: 0.33
Nodes (6): CLI usage, Console and API usage, Hard constraints and blockers, Reset from Parent, What it does, When to recommend it

### Community 218 - "Step 3: Fix"
Cohesion: 0.33
Nodes (6): Application-side aggregation, High-frequency queries on static data, JOIN duplication, Missing pagination, Step 3: Fix, Unused columns (SELECT \*)

### Community 219 - "publish_cli.py"
Cohesion: 0.15
Nodes (3): PublishBaseline, PublishState, StaleRunError

### Community 220 - "FilterSettings"
Cohesion: 0.14
Nodes (13): A1. How filtering works, A2. Change filters with config only, A3. Soft preferences (no code), A4. Add a new kind of hard filter (recipe), A5. Other filter ideas, A6. After you change a filter, A7. Searching a different type of job entirely, Part A. Job filters (+5 more)

### Community 221 - "test_skill_guards.py"
Cohesion: 0.48
Nodes (4): found(), test_new_tools_match_on_their_full_phrase(), test_ordinary_words_do_not_trigger_skills(), test_real_phrases_still_match()

### Community 222 - "E. Roadmap"
Cohesion: 0.40
Nodes (5): E. Roadmap, Future / growth-triggered, Immediate (next 7 days) — high value, Medium term (quarter), Short term (30 days)

### Community 223 - "Monitoring"
Cohesion: 0.40
Nodes (5): MON-01 — No database-capacity or limit alerting, MON-02 — No data-freshness alert, MON-03 — Monitoring retention is one day and not exportable, MON-04 — Pipeline alerting is implemented, Monitoring

### Community 224 - "Getting Started with Neon"
Cohesion: 0.67
Nodes (3): Check the CLI, then credentials, Getting Started with Neon, Set up agent tooling and link the project

### Community 225 - "Neon Documentation"
Cohesion: 0.67
Nodes (3): Fetching Docs as Markdown, Finding the Right Page, Neon Documentation

### Community 226 - "Neon Infrastructure as Code"
Cohesion: 0.67
Nodes (3): Function Triggers, Neon Infrastructure as Code, Type-safe env vars with parseEnv

### Community 227 - "ci.yml"
Cohesion: 0.20
Nodes (9): concurrency, cancel-in-progress, group, name, on, pull_request, push, concurrency (+1 more)

### Community 228 - ".from_env"
Cohesion: 0.15
Nodes (10): loader(), _load(), create_tab(), find_tab(), tab(), test_from_env_describes_a_permission_error_and_does_not_retry_it(), open_by_key(), test_from_env_lists_tabs_once_and_defers_the_header_read() (+2 more)

### Community 229 - "layout.tsx"
Cohesion: 0.33
Nodes (3): font, metadata, viewport

### Community 230 - "db"
Cohesion: 0.33
Nodes (6): env, runs-on, timeout-minutes, NEON_DATABASE_URL, TEST_DATABASE_URL, db

### Community 231 - "with"
Cohesion: 0.33
Nodes (6): with, cache, cache-dependency-path, fetch-depth, node-version-file, persist-credentials

### Community 232 - "JobUpdate"
Cohesion: 0.18
Nodes (4): JobUpdate, deliver_digest(), Delivery, validate_update()

### Community 233 - "repos"
Cohesion: 0.33
Nodes (5): id, repos, hooks, repo, rev

### Community 234 - "test_retention.py"
Cohesion: 0.32
Nodes (12): ago(), job_row(), plan(), stored(), test_a_plan_that_deletes_most_of_the_sheet_is_blocked(), test_dry_run_and_blocked_plans_change_nothing(), test_jobs_not_seen_for_a_week_become_inactive_once(), test_logs_and_audit_rows_use_their_own_ages() (+4 more)

### Community 235 - "brief.py"
Cohesion: 0.47
Nodes (3): _breakdown(), _bullets(), render_brief()

### Community 237 - "steps"
Cohesion: 0.17
Nodes (12): jobs, run, runs-on, steps, timeout-minutes, continue-on-error, id, if (+4 more)

### Community 238 - "load_sources"
Cohesion: 0.27
Nodes (7): load_sources(), test_categories_source_polls_the_widened_feed_set(), test_every_shipped_source_is_enabled_verified_and_documented(), test_himalayas_pages_deeper_without_changing_the_verified_page_size(), test_jobicy_asks_for_the_largest_verified_page(), test_support_profile_keeps_the_single_support_feed(), test_the_support_feed_is_fetched_once_through_the_shared_source()

### Community 239 - "The `publish` command"
Cohesion: 0.22
Nodes (9): CLI, Guards, Refresh transaction, Rules for what gets published (in order), Secret, The `publish` command, When the pipeline has stopped running, Where the code goes (+1 more)

### Community 240 - "with"
Cohesion: 0.22
Nodes (9): with, cache, cache-dependency-path, if-no-files-found, name, path, persist-credentials, python-version (+1 more)

### Community 241 - "ChecksumMismatch"
Cohesion: 0.22
Nodes (3): ChecksumMismatch, MigrationSyntaxError, TransactionControlLeaked

### Community 242 - "wave-3.md"
Cohesion: 0.29
Nodes (6): Acceptance criteria, Dependencies, Goal, Human in the loop, Notes, Spec

### Community 243 - "strip_transaction_control"
Cohesion: 0.33
Nodes (3): _is_bare_begin(), _is_bare_commit(), strip_transaction_control()

### Community 244 - "build_parser"
Cohesion: 0.53
Nodes (4): _add_profile_args(), _add_settings_arg(), _add_storage_args(), build_parser()

### Community 245 - "load"
Cohesion: 0.47
Nodes (3): _checksum(), load(), _sort_key()

### Community 246 - "mode"
Cohesion: 0.40
Nodes (5): mode, default, description, options, type

## Knowledge Gaps
- **6 isolated node(s):** `open_pr_branches`, `BLOCKS`, `DEPENDS_ON`, `ISSUE_NUMBER`, `ISSUE_TITLE` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1930 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **28 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Verification log — PostgreSQL audit (job-scraper)` connect `check_guard` to `neon.py`, `test_neon_integration.py`, `verification-log.md`, `test_retention.py`?**
  _High betweenness centrality (0.044) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `FakeAPIError` (e.g. with `FormatFailsOnceBook` and `TabVanishesBeforeRetryBook`) actually correct?**
  _`FakeAPIError` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `open_pr_branches`, `BLOCKS`, `DEPENDS_ON` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `models/__init__.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06586538461538462 - nodes in this community are weakly interconnected._
- **Why does `enabled_profiles()` connect `ConfigError` to `cli.py`, `Profile Switch Visibility Investigation Report`?**
  _High betweenness centrality (0.032) - this node is a cross-community bridge._
- **Are the 31 inferred relationships involving `StorageError` (e.g. with `Failure handling` and `cmd_brief()`) actually correct?**
  _`StorageError` has 31 INFERRED edges - model-reasoned connections that need verification._
- **Should `ConfigError` be split into smaller, more focused modules?**
  _Cohesion score 0.10241545893719807 - nodes in this community are weakly interconnected._