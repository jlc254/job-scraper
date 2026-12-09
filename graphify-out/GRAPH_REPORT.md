# Graph Report - job-scraper  (2026-12-09)

## Corpus Check
- 263 files · ~259,830 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: (none) 5, .example 2, .in 2)

## Summary
- 3310 nodes · 6741 edges · 229 communities (192 shown, 24 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 423 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `26d427c0`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_notifications.py
- test_matching.py
- scorer.py
- ConfigError
- runner.py
- HttpClient
- google_sheets.py
- SQLiteStorage
- load_runtime_settings
- Managed Better Auth: implement login
- PostgreSQL Audit Remediation Implementation Plan
- test_security_checklist.py
- Lakebase Postgres Branching
- Part B. Other job boards
- digest.py
- package.json
- What You Must Do When Invoked
- Installation & Setup Guide
- test_health.py
- servers
- test_workflows.py
- dedupe.py
- test_verify_vercel_project.py
- notify.py
- Neon
- StorageError
- models/__init__.py
- cli.py
- make_job
- TelegramNotifier
- Neon Functions
- 4. Step-by-step installation
- filters.ts
- test_publish.py
- test_pin_actions.py
- 02. Source Catalog
- 03. Legal and Responsible Use
- 04. Architecture
- 10. Development Plan
- 11. What each phase handled
- Storage
- docs/README.md
- Phase 7 notes: monitoring and reliability hardening
- graphify reference: extra exports and benchmark
- 00. Product Requirements Document (PRD)
- 1. Functional Requirements
- 06. Matching and Scoring
- 09. Scheduling and Setup
- Phase 6 notes: scheduling on GitHub Actions
- pin_actions.py
- Job Scraper: Complete Guide
- Looker Studio dashboard
- Phase 8 notes: Looker Studio dashboard
- test_retention.py
- 07. Reliability and Monitoring
- 13. Neon Database, Migration and Publish Command
- graphify reference: query, path, explain
- 05. Data Model
- 7. How one run works, and what is stored where
- PR Violations Investigation Report
- 8. Running it day to day
- load_fixture
- _NeonHandler
- graphify reference: add a URL and watch a folder
- graphify reference: commit hook and native CLAUDE.md integration
- graphify reference: incremental update and cluster-only
- 5. The websites it reads
- format.ts
- graphify reference: GitHub clone and cross-repo merge
- graphify reference: transcribe video and audio
- 12. Quiz and FAQ
- jobscraper/dashboard.py
- AGENTS.md
- extraction-spec.md
- PHASE2.md
- PHASE3.md
- PHASE4.md
- PHASE5.md
- ci_run.sh
- lock.sh
- jobscraper
- Neon AI Gateway
- 14. Frontend Dashboard
- Lakebase Postgres
- NeonError
- Semantic Vector Search
- PostgresStorage
- compilerOptions
- run_publish
- test_http.py
- build_rows
- test_phase3.py
- filters.py
- Postgres Egress Optimizer
- 11. Coding Standards
- NeonPublisher
- Neon publish: wiring it into the repo
- Worksheet
- Neon Object Storage
- 15. Multi-profile
- Client-side reactivity
- Job dashboard (frontend)
- next.config.mjs
- neon
- test_dashboard.py
- next-env.d.ts
- output.py
- _NeonHandler
- Server-side rendering
- load_scoring
- [id]/page.tsx
- neon-postgres/SKILL.md
- build_digest
- app/page.tsx
- Managing Lakebase Search with Drizzle
- Claimable Neon
- DashboardTable
- queries.ts
- Stub
- test_skill_guards.py
- Full-Text Search with BM25 Ranking
- Setup Flow
- Troubleshooting and Neon-Specific Performance
- pipeline.py
- Function Triggers
- Logs: CLI, Loki, and SDK pagination
- Optimistic mutations
- Restore drill — first PITR restore of `neondb`
- function-triggers.md
- parse-env.md
- sdk.md
- Subscribing to queries
- Role verification — which role does the production dashboard authenticate as?
- verify_vercel_project.sh
- Defining queries
- config.py
- settings.py
- Sentry (errors, logs, and traces)
- Neon Realtime
- FakeNotifier
- create_db_audit_issues.sh
- Production hardening for Neon Functions
- Scorer
- Mastra agents with Mastra Studio observability
- Shipping native binaries with a Function
- Server-sent events (SSE) on Neon Functions
- AI SDK agents on Neon Functions
- breakdown.ts
- MCP servers on Neon Functions
- Defining live queries
- WebSocket Servers
- neon_preview_branch.sh
- FakeAPIError
- Profile Switch Visibility Investigation Report
- 2026-10-26-widen-community-profile.md
- DB Audit W1 — Secret Scanning, Preview Sweep, Weekly Verified Backup Implementation Plan
- calibrate.py
- SchemaError
- PostgreSQL Audit — job-scraper (Neon Free Tier)
- Security
- migrate.py
- cli.sh
- wave-0.md
- wave-1.md
- wave-2.md
- wave-3.md
- wave-4.md
- wave-5.md
- test_migrate.py
- D. Detailed findings
- Integrity
- Migrations
- Performance
- verification-log.md
- 08. Security
- neon_branch_sweep.sh
- Clock
- check_source
- test_db_health.py
- build_parser
- brief.py
- db_dump.sh
- FakeBook
- Lakebase Postgres Branching
- publish_cli.py
- SourceRun
- timedelta
- conftest.py
- Timeout baseline — role ceilings for `jobs_reader` and `jobs_publisher`
- logging.py
- db_health.py
- test_helpers.py
- Postgres Egress Optimizer
- test_branch_pagination_cursor_is_url_encoded
- neon/SKILL.md
- Getting started with Neon: skills, CLI, MCP, and linking
- Recovery targets and restore procedure — job-scraper (Neon Free Tier)
- The `publish` command
- 2026-11-26 — GitHub Actions artifact restored into a fresh Neon branch
- test_schema_dump.py
- Example `neon.ts`
- Query plans and index usage — after remediation
- Security decisions — job-scraper (Neon Free Tier)
- test_project_usage_rejects_unusable_payloads
- Reset from Parent
- Step 3: Fix
- _TextExtractor
- fixture
- Schema
- E. Roadmap
- Monitoring
- Getting Started with Neon
- Neon Documentation
- Neon Infrastructure as Code
- schema_dump.sh
- publisher_env

## God Nodes (most connected - your core abstractions)
1. `FakeAPIError` - 59 edges
2. `StorageError` - 55 edges
3. `GoogleSheetsStorage` - 52 edges
4. `SQLiteStorage` - 44 edges
5. `make_job()` - 44 edges
6. `FakeWorksheet` - 44 edges
7. `HttpClient` - 42 edges
8. `Storage` - 38 edges
9. `ConfigError` - 36 edges
10. `make_app()` - 36 edges

## Surprising Connections (you probably didn't know these)
- `test_default_settings_match_the_plan()` --uses--> `HealthSettings`  [INFERRED]
  tests/test_health.py → src/jobscraper/utils/health.py
- `test_redaction_filter()` --uses--> `RedactionFilter`  [INFERRED]
  tests/test_helpers.py → src/jobscraper/utils/logging.py
- `_load_entries()` --indirect_call--> `profile()`  [INFERRED]
  src/jobscraper/cli.py → tests/test_matching.py
- `_load_entries()` --indirect_call--> `scoring()`  [INFERRED]
  src/jobscraper/cli.py → tests/test_matching.py
- `test_settings_defaults_and_errors()` --uses--> `ConfigError`  [INFERRED]
  tests/test_matching.py → src/jobscraper/config.py

## Import Cycles
- None detected.

## Communities (229 total, 24 thin omitted)

### Community 0 - "test_notifications.py"
Cohesion: 0.21
Nodes (23): Any, mock, parametrize, row(), test_detailed_report_only_when_a_source_has_problems(), test_job_block_follows_the_doc_04_layout(), test_job_block_variants(), test_many_jobs_split_into_messages_of_ten_without_repeats() (+15 more)

### Community 1 - "test_matching.py"
Cohesion: 0.16
Nodes (36): factor(), job(), Any, parametrize, test_action_apply_now_when_deadline_close(), test_bonus_in_a_sentence_is_not_a_heading(), test_breakdown_is_json_serialisable_and_versioned(), test_custom_filter_config_replaces_defaults() (+28 more)

### Community 2 - "scorer.py"
Cohesion: 0.13
Nodes (23): field_validator, build_checklist(), build_explanation(), Explanation, Job, Gaps and recommendations (doc 06): transferable strengths, action, checklist., One primary action by rule, then advisories that must not be hidden by it., FR-9: for Top and Strong matches only. (+15 more)

### Community 3 - "ConfigError"
Cohesion: 0.12
Nodes (36): ConfigError, Exception, Config file missing or invalid. Fail fast with a clear message., _check_unique(), enabled_profiles(), _entry(), legacy_profile(), load_profiles() (+28 more)

### Community 4 - "runner.py"
Cohesion: 0.08
Nodes (32): gate_reason(), One entry under `sources:` in sources.yaml., Return why a source may not run, or None when it passes the gate., SourceConfig, default_client_factory(), ClientFactory, datetime, Job (+24 more)

### Community 5 - "HttpClient"
Cohesion: 0.07
Nodes (37): RobotFileParser, WeWorkRemotelyAdapter, BlockedError, FetchError, NotFoundError, RateLimitedError, Exception types. Each maps to one source status in the runner., HTTP 401/403. Never retried, never worked around. (+29 more)

### Community 6 - "google_sheets.py"
Cohesion: 0.12
Nodes (22): ExcludedRecord, BaseModel, What the dedupe step needs to know about a job already in storage., A job removed by a hard filter, kept in the Excluded tab as an audit trail., StoredJob, Google Sheets backend (D3). Columns are addressed by header name, never…, Postgres backend for local development. Same column rules as the Sheet.…, excluded_to_row() (+14 more)

### Community 7 - "SQLiteStorage"
Cohesion: 0.10
Nodes (27): Job scraper: finds customer-care jobs from permitted sources., Any, Job, Path, Validate table name against the whitelist and return the safe name., Simulate the owner editing a user column in the Sheet., SQLiteStorage, env() (+19 more)

### Community 8 - "load_runtime_settings"
Cohesion: 0.14
Nodes (25): _older_than(), plan_retention(), datetime, Retention (FR-13, doc 03): remove what has aged out, never touch what the owner…, Plan from the stored tables and, unless dry_run, apply. Raises StorageError on…, Unreadable or empty timestamps are never treated as old, so nothing is deleted…, RetentionPlan, RetentionSettings (+17 more)

### Community 9 - "Managed Better Auth: implement login"
Cohesion: 0.08
Nodes (23): Auth emails, Cross-subdomain vs bearer JWT, Data API identity, Environment, Managed Better Auth: implement login, Next.js, Organization invitations, Packages (+15 more)

### Community 10 - "PostgreSQL Audit Remediation Implementation Plan"
Cohesion: 0.06
Nodes (30): Global Constraints, PostgreSQL Audit Remediation Implementation Plan, Review Focus, Rollback notes, Sequencing and independence, Task 10: Assert post-publish consistency and emit a machine-readable summary, Task 11: Freshness, size, and branch-cap health checks, Task 12: A migration runner that records checksums (+22 more)

### Community 11 - "test_security_checklist.py"
Cohesion: 0.20
Nodes (8): capture_logs(), stop(), Any, mock, Machine-checkable items from the doc 08 pre-deployment checklist. Items that…, test_a_fake_api_key_never_appears_in_logs_or_errors(), test_a_fake_telegram_token_never_appears_in_logs_or_errors(), test_redaction_catches_a_token_pasted_into_a_message()

### Community 12 - "Lakebase Postgres Branching"
Cohesion: 0.08
Nodes (25): Beta Support Guidance (Mandatory), Branch Type Decision, Branching in CI/CD, CLI usage, Console and API usage, Create a Normal Branch (Preferred for Real-Data Migration Testing), Create a Schema-Only Branch (Beta, Sensitive Data), Example 1: Migration testing with realistic data (+17 more)

### Community 13 - "Part B. Other job boards"
Cohesion: 0.07
Nodes (28): 0. Quick answers, A1. How filtering works, A2. Change filters with config only, A3. Soft preferences (no code), A4. Add a new kind of hard filter (recipe), A5. Other filter ideas, A6. After you change a filter, A7. Searching a different type of job entirely (+20 more)

### Community 14 - "digest.py"
Cohesion: 0.17
Nodes (22): clean(), format_job(), has_problems(), _posted(), datetime, Build the Telegram digest and follow-up reminders from stored rows (doc 04, doc…, Unnotified Top and Strong jobs, plus up to `max_potential` recent Potential…, One safe line: no control or bidi characters, collapsed whitespace, length-… (+14 more)

### Community 15 - "package.json"
Cohesion: 0.04
Nodes (46): font, metadata, viewport, dependencies, @neondatabase/serverless, next, pg, react (+38 more)

### Community 16 - "What You Must Do When Invoked"
Cohesion: 0.08
Nodes (24): For /graphify add and --watch, For /graphify query, For the commit hook and native CLAUDE.md integration, For --update and --cluster-only, /graphify, Honesty Rules, Interpreter guard for subcommands, Part A - Structural extraction for code files (+16 more)

### Community 17 - "Installation & Setup Guide"
Cohesion: 0.08
Nodes (22): 1. Find your Source IDs, 1. Using a Virtual Environment (Highly Recommended), 2. Installing Dependencies, 2. Run a Single Source, 3. Configuration, 3. How to Verify the Data, 🛠 Detailed Setup Steps, Installation & Setup Guide (+14 more)

### Community 18 - "test_health.py"
Cohesion: 0.11
Nodes (43): How a source ended a run (doc 07)., SourceStatus, alert_text(), _by_source(), evaluate_health(), Finding, format_health_table(), needs_attention() (+35 more)

### Community 19 - "servers"
Cohesion: 0.20
Nodes (9): mcp, servers, type, url, $schema, neon, vercel, type (+1 more)

### Community 20 - "test_workflows.py"
Cohesion: 0.12
Nodes (32): load(), Any, parametrize, Path, Static checks that keep the workflows inside the rules in docs 08, 09 and 11.…, _requirement_blocks(), steps(), test_checkout_does_not_persist_credentials() (+24 more)

### Community 21 - "dedupe.py"
Cohesion: 0.07
Nodes (37): Counter, _is_location_segment(), normalize_company(), normalize_title(), Lowercase, drop bracketed text, location suffixes, punctuation and level noise., Lowercase, remove punctuation and trailing legal suffixes., fingerprint(), normalize_job() (+29 more)

### Community 22 - "test_verify_vercel_project.py"
Cohesion: 0.13
Nodes (56): list, MakeApp, _EnvHandler, FlatEnvList, make_app(), preview_env_vars(), preview_secrets_env(), project() (+48 more)

### Community 23 - "notify.py"
Cohesion: 0.36
Nodes (6): Digest, deliver_digest(), Delivery, datetime, Send a planned digest and mark what was delivered, so nothing is sent twice…, Send one message at a time and mark its rows straight after it is delivered. If…

### Community 24 - "Neon"
Cohesion: 0.14
Nodes (14): Architecture: How to Use Neon, Backend Primitives, Branch-First Dev Flow, Checkout, `neon.ts`, and local env files, Choosing the Right Skill, Convert an app onto Neon, Installing and Updating Skills, Manage Neon Resources (+6 more)

### Community 25 - "StorageError"
Cohesion: 0.09
Nodes (35): JobUpdate, Changes to system-owned columns of an existing row. Never user columns., GoogleSheetsStorage, Rewrite each Dash_* tab completely. Looker Studio reads one worksheet per data…, Storage unreachable, over quota, or asked to break an ownership rule., StorageError, test_writing_dashboard_tabs_needs_the_spreadsheet_handle(), test_sheet_marks_rows_appended_in_the_same_run() (+27 more)

### Community 26 - "models/__init__.py"
Cohesion: 0.07
Nodes (59): EmploymentType, ExperienceLevel, Job, make_job_id(), Pydantic models shared by adapters, runner and (later) storage., Per-source outcome recorded by the runner (doc 04)., Stable ID: first 12 hex of sha1(source + source_job_id) (doc 05)., One unmapped record exactly as the source returned it. (+51 more)

### Community 27 - "cli.py"
Cohesion: 0.12
Nodes (37): CLI entry point: python main.py run --dry-run --no-notify, build_storage(), cmd_brief(), cmd_calibrate(), cmd_cleanup(), cmd_dashboard(), cmd_health(), cmd_publish() (+29 more)

### Community 28 - "make_job"
Cohesion: 0.24
Nodes (17): later(), make_job(), Any, datetime, Job, A normalized Job with sensible defaults. Override any field., run(), test_cross_source_fingerprint_merges_and_prefers_employer_domain() (+9 more)

### Community 29 - "TelegramNotifier"
Cohesion: 0.10
Nodes (19): Client, cmd_notify_test(), Notifier, ABC, Notifier interface (D17). A second channel is a new file that implements this., Deliver plain-text messages in order. Never raises for delivery problems., Deliver one short alert. Returns whether it was delivered., _describe() (+11 more)

### Community 30 - "Neon Functions"
Cohesion: 0.09
Nodes (22): Application instrumentation, Architecture: Where Functions Fit, Availability, Built-in branch logs, Connecting to Postgres, Develop Locally and Deploy, Environment Variables, Function Triggers (+14 more)

### Community 31 - "4. Step-by-step installation"
Cohesion: 0.15
Nodes (13): 4.0 What you need first, 4.10 Put it on GitHub (this is what makes it automatic), 4.11 Build the dashboard, 4.1 Get the code, 4.2 Local environment, 4.3 Telegram bot, 4.4 Google Sheet and service account, 4.5 Configure (+5 more)

### Community 32 - "filters.ts"
Cohesion: 0.12
Nodes (26): activeFilterCount(), clamp(), clampLimit(), DEFAULT_TIERS, Filters, first(), FOUND_OPTIONS, int() (+18 more)

### Community 33 - "test_publish.py"
Cohesion: 0.14
Nodes (27): dropped(), one(), parametrize, Unit tests for publish.py and publish_cli.py (no network, no psycopg)., test_age_rule_and_keep_statuses(), seen(), test_bad_first_seen_dropped(), test_bad_urls_dropped() (+19 more)

### Community 34 - "test_pin_actions.py"
Cohesion: 0.26
Nodes (10): fake(), Any, test_already_pinned_lines_are_untouched_unless_update_is_requested(), test_idempotent(), test_local_actions_and_other_lines_are_ignored(), test_placeholder_without_a_version_comment_is_reported(), test_ref_without_a_comment_uses_the_ref_as_the_tag(), test_resolver_rejects_odd_input_and_prefers_the_peeled_commit() (+2 more)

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

### Community 40 - "Storage"
Cohesion: 0.10
Nodes (12): ABC, Job, Storage interface (doc 04). Backends never score, filter or notify., Everything dedupe needs about jobs already stored., Append new rows. Never overwrites existing rows., Update system-owned columns of existing rows. User columns are never written., Record one row in the Runs tab., Record jobs removed by hard filters (audit trail, kept 30 days). (+4 more)

### Community 42 - "Phase 7 notes: monitoring and reliability hardening"
Cohesion: 0.20
Nodes (9): Decisions to confirm, Doc 08 pre-deployment checklist, New commands, Phase 7 notes: monitoring and reliability hardening, Retention (runs once a day, on the morning run, or by hand), Suggested changes to the runbook (doc 12), Testing status, honestly, This replaces the synthetic fixtures (+1 more)

### Community 43 - "graphify reference: extra exports and benchmark"
Cohesion: 0.22
Nodes (8): graphify reference: extra exports and benchmark, Step 6b - Wiki (only if --wiki flag), Step 7 - Neo4j export (only if --neo4j or --neo4j-push flag), Step 7a - FalkorDB export (only if --falkordb or --falkordb-push flag), Step 7b - SVG export (only if --svg flag), Step 7c - GraphML export (only if --graphml flag), Step 7d - MCP server (only if --mcp flag), Step 8 - Token reduction benchmark (only if total_words > 5000)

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

### Community 48 - "Phase 6 notes: scheduling on GitHub Actions"
Cohesion: 0.22
Nodes (8): Decisions to confirm, Expect these on the first CI run, Healthchecks.io (dead-man's switch), Phase 6 notes: scheduling on GitHub Actions, Secrets (Settings, Secrets and variables, Actions), Two things you must do before the first run, Verification (doc 10), What the workflow does

### Community 49 - "pin_actions.py"
Cohesion: 0.28
Nodes (7): main(), pin_text(), Resolver, Pin every `uses:` line in .github/workflows to a full commit SHA (doc 08).…, Commit SHA behind a tag. Annotated tags are peeled to the commit., Return (new text, problems). Local actions and already-pinned lines are left…, resolve()

### Community 50 - "Job Scraper: Complete Guide"
Cohesion: 0.25
Nodes (7): 10. Troubleshooting, 1. What this is, and an honest status, 2. How the pieces connect, 3. Keys and secrets, 6. Tools and libraries used, 9. Command reference and exit codes, Job Scraper: Complete Guide

### Community 51 - "Looker Studio dashboard"
Cohesion: 0.25
Nodes (7): How the data gets there, Looker Studio dashboard, Step 1: create one data source per tab, Step 2: check the field types, Step 3: calculated fields (in the `Dash_Jobs` data source), Step 4: build the pages, Troubleshooting

### Community 52 - "Phase 8 notes: Looker Studio dashboard"
Cohesion: 0.25
Nodes (7): Decisions to confirm, Phase 8 notes: Looker Studio dashboard, Privacy, Setup (once), Still optional (not built), What I could and could not do, What was verified, and what was not

### Community 53 - "test_retention.py"
Cohesion: 0.32
Nodes (12): ago(), job_row(), plan(), stored(), test_a_plan_that_deletes_most_of_the_sheet_is_blocked(), test_dry_run_and_blocked_plans_change_nothing(), test_jobs_not_seen_for_a_week_become_inactive_once(), test_logs_and_audit_rows_use_their_own_ages() (+4 more)

### Community 54 - "07. Reliability and Monitoring"
Cohesion: 0.29
Nodes (6): 07. Reliability and Monitoring, Failure handling, Logging, Per-source status, Run report (sent to Telegram and stored in the Runs tab), Testing strategy

### Community 55 - "13. Neon Database, Migration and Publish Command"
Cohesion: 0.13
Nodes (14): 13. Neon Database, Migration and Publish Command, Column mapping (34 Sheet columns), Decisions (add to the log in doc 00), Free-tier assessment (verified 10 Oct 2026), Integration tests, Local-first order of work, Manual verification, Not pushed (10 Sheet columns) (+6 more)

### Community 56 - "graphify reference: query, path, explain"
Cohesion: 0.33
Nodes (5): For /graphify explain, For /graphify path, graphify reference: query, path, explain, Step 0 — Constrained query expansion (REQUIRED before traversal), Step 1 — Traversal

### Community 57 - "05. Data Model"
Cohesion: 0.33
Nodes (5): 05. Data Model, Deduplication, Google Sheet layout, Job record, Normalization notes

### Community 58 - "7. How one run works, and what is stored where"
Cohesion: 0.33
Nodes (6): 7.1 The steps of a run, 7.2 Your Google Sheet, 7.3 Hard filters (a job that fails is excluded and logged), 7.4 Scoring (100 points, every point has a reason), 7.5 What you receive, 7. How one run works, and what is stored where

### Community 59 - "PR Violations Investigation Report"
Cohesion: 0.10
Nodes (19): Most critical (P1 — blocks correct operation), Most insidious (silent wrong behavior), PR Violations Investigation Report, Summary of Findings, Violation 10 — `config/profiles.yaml:38`, Violation 11 — `src/jobscraper/profiles.py:51`, Violation 12 — `src/jobscraper/profiles.py:118`, Violation 13 — `src/jobscraper/profiles.py:180` (+11 more)

### Community 60 - "8. Running it day to day"
Cohesion: 0.40
Nodes (5): 8. Running it day to day, Common jobs, Daily (about 5 minutes), Weekly (about 15 minutes), What an alert means and what to do

### Community 61 - "load_fixture"
Cohesion: 0.19
Nodes (27): Run every enabled, verified source. One source failing never stops the rest., run_sources(), RunOutcome, load_fixture(), Any, factory(), Any, mock (+19 more)

### Community 62 - "_NeonHandler"
Cohesion: 0.14
Nodes (31): branch(), neon_api(), _NeonHandler, Any, BaseHTTPRequestHandler, CompletedProcess, fixture, parametrize (+23 more)

### Community 63 - "graphify reference: add a URL and watch a folder"
Cohesion: 0.50
Nodes (3): For /graphify add, For --watch, graphify reference: add a URL and watch a folder

### Community 64 - "graphify reference: commit hook and native CLAUDE.md integration"
Cohesion: 0.50
Nodes (3): For git commit hook, For native CLAUDE.md integration, graphify reference: commit hook and native CLAUDE.md integration

### Community 65 - "graphify reference: incremental update and cluster-only"
Cohesion: 0.50
Nodes (3): For --cluster-only, For --update (incremental re-extraction), graphify reference: incremental update and cluster-only

### Community 66 - "5. The websites it reads"
Cohesion: 0.50
Nodes (4): 5.1 Working readers, 5.2 How politely it behaves, 5.3 Sites reviewed but not read, 5. The websites it reads

### Community 67 - "format.ts"
Cohesion: 0.15
Nodes (24): JobPage(), FilterDisclosure(), FilterPanel(), Opt, JobCard(), dayNumber(), daysBetween(), deadlineNote() (+16 more)

### Community 70 - "12. Quiz and FAQ"
Cohesion: 0.67
Nodes (3): 12. Quiz and FAQ, Question 1 (your question), Self-check quiz (click an answer line to reveal it)

### Community 71 - "jobscraper/dashboard.py"
Cohesion: 0.26
Nodes (19): _breakdown(), build_dashboard(), build_from_storage(), _float(), _int(), _job_row(), _local_date(), _local_dt() (+11 more)

### Community 84 - "Neon AI Gateway"
Cohesion: 0.12
Nodes (16): Availability, Build Agents with Mastra (Recommended), Build Agents with the Vercel AI SDK (Recommended), Enabling the gateway: plan and model access, Environment Variables, Further Reading, Generate Embeddings with the AI SDK, List Available Models at Runtime (`/v1/models`) (+8 more)

### Community 87 - "14. Frontend Dashboard"
Cohesion: 0.07
Nodes (26): 14. Frontend Dashboard, Apply button, Data access, Decisions (add to the log in doc 00), Display rules, End-to-end checklist (manual, before deploy), Environment variables, Filters and sorting (+18 more)

### Community 88 - "Lakebase Postgres"
Cohesion: 0.12
Nodes (17): Autoscaling, Branching, Computes, Connection Pooling, Egress Optimization, Free Plan Limits, Gotchas, Instant Restore (+9 more)

### Community 89 - "NeonError"
Cohesion: 0.09
Nodes (29): Cursor, NamedTuple, __getattr__(), Storage backends (doc 04). Backends never score, filter or notify. This package…, Lazily import backends so ``import jobscraper.storage`` stays light., _adapt(), NeonError, PublishBaseline (+21 more)

### Community 90 - "Semantic Vector Search"
Cohesion: 0.18
Nodes (11): AI SDK (Recommended), Build the Index, Contents, Create the Extension, OpenAI SDK Alternative, Prepare Embeddings, Query, Semantic Vector Search (+3 more)

### Community 91 - "PostgresStorage"
Cohesion: 0.13
Nodes (6): _connect(), PostgresStorage, Any, Connection, Job, Connect to Postgres, creating the configured database on first run.

### Community 92 - "compilerOptions"
Cohesion: 0.10
Nodes (19): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+11 more)

### Community 93 - "run_publish"
Cohesion: 0.17
Nodes (27): RowLoader, Read each profile's Sheet, apply the rules, and refresh that profile's slice of…, run_publish(), PublishSettings, BaseModel, The `publish:` block of config/settings.yaml. Every value has a safe default., FakeNeonError, FakeStaleRunError (+19 more)

### Community 94 - "test_http.py"
Cohesion: 0.23
Nodes (20): Any, mock, parametrize, test_429_not_retried_and_retry_after_capped(), test_gives_up_after_three_attempts(), test_host_outside_allowlist_rejected(), test_no_retry_statuses(), test_non_https_rejected() (+12 more)

### Community 95 - "build_rows"
Cohesion: 0.14
Nodes (22): _breakdown(), build_rows(), _names(), _or_none(), PublishPlan, Any, datetime, Turn Sheet rows into publishable Neon rows (doc 13). Pure functions, no I/O.… (+14 more)

### Community 96 - "test_phase3.py"
Cohesion: 0.20
Nodes (15): Acme: Support Agent' -> ('Acme', 'Support Agent'). No colon means no company., split_title(), Any, mock, One dead feed is a partial error; the live feeds still deliver their jobs., The second id is the same parser over a wider feed list; one request per feed., test_company_domain_only_for_employer_sites(), test_jobicy_fetch_and_map() (+7 more)

### Community 97 - "filters.py"
Cohesion: 0.12
Nodes (25): Pattern, _build_segment_index(), _compile(), Exclusion, JobFilters, _keyword_regex(), Job, Match (+17 more)

### Community 98 - "Postgres Egress Optimizer"
Cohesion: 0.12
Nodes (16): Application-side aggregation, Check if pg_stat_statements is available, Diagnostic queries, Further Reading, Handle empty stats, High-frequency queries on static data, Interpret the results, JOIN duplication (+8 more)

### Community 99 - "11. Coding Standards"
Cohesion: 0.18
Nodes (11): 11. Coding Standards, Configuration, Definition of done (per task), Error handling, Git workflow, Language and tooling, Logging, Naming and style (+3 more)

### Community 100 - "NeonPublisher"
Cohesion: 0.12
Nodes (31): Event, NeonPublisher, BaseException, count(), fresh_schema(), _hold_profile_lock(), insert(), _insert() (+23 more)

### Community 101 - "Neon publish: wiring it into the repo"
Cohesion: 0.22
Nodes (8): 1. Dependencies and config, 2. CLI glue (adapt names to your `cli.py`), 3. Workflow (`.github/workflows/daily.yml`), 4. Order of work, 5. Doc updates, Behavior notes, Neon publish: wiring it into the repo, What I could not see (please check)

### Community 102 - "Worksheet"
Cohesion: 0.07
Nodes (15): Protocol, col_letter(), delete(), write(), Any, Job, T, Add any missing columns at the end of the header row. Never reorders. (+7 more)

### Community 103 - "Neon Object Storage"
Cohesion: 0.12
Nodes (15): Architecture: Where Object Storage Fits, Availability, Built-in Branch Logs, CLI Bucket and Object Commands, Environment Variables, Further Reading, Neon Documentation, Neon Infrastructure as Code (`neon.ts`) (+7 more)

### Community 104 - "15. Multi-profile"
Cohesion: 0.13
Nodes (14): 15. Multi-profile, Dashboard without a login, Database migration, Decisions (add to the log in doc 00), Deferred, Edits to the pages (not seen, so described), Files in this drop, How a run works now (+6 more)

### Community 105 - "Client-side reactivity"
Cohesion: 0.12
Nodes (16): Changing query parameters, Client-side reactivity, Contents, Create the collection, Handling errors, initialData, Manage optimistic state, Other frameworks (+8 more)

### Community 106 - "Job dashboard (frontend)"
Cohesion: 0.33
Nodes (5): Before you trust it (O10), Job dashboard (frontend), Notes and decisions, Run locally (against local PostgreSQL), Structure

### Community 108 - "neon"
Cohesion: 0.20
Nodes (5): neon(), _baseline(), replace_jobs(), fixture, A fake storage.neon so these tests need neither psycopg nor a database.

### Community 109 - "test_dashboard.py"
Cohesion: 0.23
Nodes (25): build(), job_row(), Any, record(), sheets(), tab(), test_a_changed_layout_is_reformatted(), test_a_refresh_replaces_everything_and_does_not_reformat_an_unchanged_layout() (+17 more)

### Community 115 - "output.py"
Cohesion: 0.33
Nodes (6): format_report(), datetime, Job, Path, CSV export and the plain-text run report (doc 07 format)., write_csv()

### Community 117 - "_NeonHandler"
Cohesion: 0.17
Nodes (24): branch(), neon_api(), _NeonHandler, Any, BaseHTTPRequestHandler, CompletedProcess, fixture, parametrize (+16 more)

### Community 118 - "Server-side rendering"
Cohesion: 0.13
Nodes (15): Contents, Create a `DbClient` per router, Define the collection, Examples, Keep row shapes identical, Keep secrets on the server, Open the connection in the browser, Render the initial rows straight away (+7 more)

### Community 119 - "load_scoring"
Cohesion: 0.24
Nodes (13): _load(), load_profile(), load_scoring(), Any, BaseModel, Path, test_support_profile_leaves_the_language_list_empty(), Path (+5 more)

### Community 120 - "[id]/page.tsx"
Cohesion: 0.23
Nodes (9): dynamic, ScoreBadge(), fmt(), ScoreBreakdown(), SkillChips(), RawParams, formatScore(), tierLabel() (+1 more)

### Community 121 - "neon-postgres/SKILL.md"
Cohesion: 0.36
Nodes (4): Adapt the Hybrid Search, Hybrid Search, Rerank with Jev, RRF Example

### Community 122 - "build_digest"
Cohesion: 0.16
Nodes (19): Batch, build_digest(), DigestConfig, due_follow_ups(), format_follow_ups(), Applied jobs whose follow-up date has arrived and has not been reminded yet.…, The RUN line from doc 04, for example: 4 sources ok, 1 degraded (Jobicy: 0…, Plan the messages. An empty digest is only worth sending in the morning, or… (+11 more)

### Community 123 - "app/page.tsx"
Cohesion: 0.16
Nodes (19): dynamic, Home(), ORDER, OverviewStrip(), pageWindow(), Pagination(), ProfileSwitcher(), toQueryString() (+11 more)

### Community 124 - "Managing Lakebase Search with Drizzle"
Cohesion: 0.25
Nodes (8): BM25 Index, Config, Extensions, Generate and Store Embeddings, Managing Lakebase Search with Drizzle, Query, Schema, Tune Per Query

### Community 125 - "Claimable Neon"
Cohesion: 0.29
Nodes (6): Claim, Claimable Neon, If neon claim is missing, Path, With REST, With the CLI

### Community 126 - "DashboardTable"
Cohesion: 0.12
Nodes (18): Path, One CSV per table, for a quick look or for Looker Studio's file-upload…, write_csv_dir(), csv_value(), DashboardTable, Any, datetime, Dashboard tables: tidy, typed copies of the Sheet data for Looker Studio (Data… (+10 more)

### Community 127 - "queries.ts"
Cohesion: 0.18
Nodes (16): DatabaseConfigurationError, errorProperties(), getDatabaseUrl(), isRetryable(), NeonSql, query(), runQuery(), sleep() (+8 more)

### Community 128 - "Stub"
Cohesion: 0.26
Nodes (21): assert_only_the_previous_dump_survives(), dumps(), CompletedProcess, fixture, parametrize, Path, Contract tests for scripts/db_dump.sh. The script is the only thing standing…, run() (+13 more)

### Community 129 - "test_skill_guards.py"
Cohesion: 0.48
Nodes (6): found(), parametrize, Diagnostics for the community profile's skill matching (doc 15, D36). skills.py…, test_new_tools_match_on_their_full_phrase(), test_ordinary_words_do_not_trigger_skills(), test_real_phrases_still_match()

### Community 130 - "Full-Text Search with BM25 Ranking"
Cohesion: 0.33
Nodes (6): Full-Text Search with BM25 Ranking, Prepare and Index Text, Query and Interpret Scores, Set Parameters at Build Time or Per Query, Set the Candidate Limit, Use Prefilter Selectively

### Community 131 - "Setup Flow"
Cohesion: 0.33
Nodes (6): 1. Select the organization and project, 2. Get the connection string, 3. Pick the connection method and driver, 4. Set up the schema, Setup Flow, When to use pooled vs direct connections

### Community 132 - "Troubleshooting and Neon-Specific Performance"
Cohesion: 0.29
Nodes (7): Choose CLI or MCP, Inspect Neon Cache Behavior Per Query, Interpret Results Safely, Performance Workflow, Pick the Diagnostic, Postgres logs, Troubleshooting and Neon-Specific Performance

### Community 133 - "pipeline.py"
Cohesion: 0.23
Nodes (16): dedupe_jobs(), persist(), process_jobs(), datetime, Job, Path, Normalize, filter, dedupe, score and persist. The runner fetches; this decides…, Re-add jobs from output/unsaved-*.json after a storage failure (doc 07). Jobs… (+8 more)

### Community 134 - "Function Triggers"
Cohesion: 0.15
Nodes (13): CLI, Delivery payload, Fields, Function Triggers, Inheritance, Local `neon dev`, Logs, MCP backup (+5 more)

### Community 136 - "Optimistic mutations"
Cohesion: 0.15
Nodes (13): Automatic management of optimistic state, Calling the routes from the frontend, Contents, How optimistic mutations work, Optimistic mutations, Render the app, Returning the `txid` from your backend, Running example (+5 more)

### Community 137 - "Restore drill — first PITR restore of `neondb`"
Cohesion: 0.20
Nodes (10): Cleanup (blocked — outstanding production binding), Current state — production is still on the drill branch, Data verification, `finalize` — what went wrong, and why it matters, Preconditions measured at run time, Repeat cadence, Restore drill — first PITR restore of `neondb`, Stability check, and why it is not proof of read-only (+2 more)

### Community 141 - "Subscribing to queries"
Cohesion: 0.15
Nodes (13): Contents, Debug subscriptions, Fetch from a server function, Fetch from an API endpoint, Getting the query to subscribe to, Handle errors, Listen for changes, Log client diagnostics (+5 more)

### Community 142 - "Role verification — which role does the production dashboard authenticate as?"
Cohesion: 0.29
Nodes (7): Corroboration from role attributes and grants, Grant scope is wider on the drill branch (2026-11-26), How the evidence was obtained, Result, Result of the sampling, Role verification — which role does the production dashboard authenticate as?, Scope and re-sampling

### Community 143 - "verify_vercel_project.sh"
Cohesion: 0.42
Nodes (8): check_build(), check_link(), check_preview_env(), check_preview_secrets(), check_secrets(), parse_error(), resolve_app_root(), verify_vercel_project.sh script

### Community 144 - "Defining queries"
Cohesion: 0.17
Nodes (12): Authorization, Contents, Defining queries, Exposing an endpoint, Exposing queries, Live authorization, Renewing sealed queries, Sealing authorized queries (+4 more)

### Community 145 - "config.py"
Cohesion: 0.18
Nodes (14): load_sources(), BaseModel, Path, Config loading and the source gate (doc 03)., Read and validate sources.yaml., SourcesFile, Shipped sources.yaml and profiles.yaml: the community profile needs more than…, test_categories_source_polls_the_widened_feed_set() (+6 more)

### Community 146 - "settings.py"
Cohesion: 0.25
Nodes (14): ExperiencePoints, FilterSettings, FreshnessPoints, IndustryPoints, LocationPoints, ProfileTitles, Validated profile and scoring configuration (doc 06, doc 11). Every point value…, SalaryFloor (+6 more)

### Community 147 - "Sentry (errors, logs, and traces)"
Cohesion: 0.20
Nodes (10): 1. Initialize before anything else, 2. Provide the DSN as a deploy-time secret, 3. Create the request span and catch route errors, 4. Errors are for failures; logs are for the story, 5. Trace the agent itself, Environment variables, Other Node integrations, Sentry error monitoring on Neon Functions (+2 more)

### Community 148 - "Neon Realtime"
Cohesion: 0.20
Nodes (10): Choose the Stack, Core Pattern, Define and Seal Queries, How It Works, More Docs, Neon Realtime, Optimistic Writes, Server-Side Rendering (+2 more)

### Community 149 - "FakeNotifier"
Cohesion: 0.23
Nodes (10): `sent` counts messages delivered in order. Sending stops at the first failure., SendResult, FakeNotifier, run_once(), stored(), test_a_failed_send_is_retried_next_run_without_repeating_the_delivered_part(), test_follow_up_reminders_are_marked_and_not_repeated(), test_marking_failure_is_reported() (+2 more)

### Community 150 - "create_db_audit_issues.sh"
Cohesion: 0.26
Nodes (11): BLOCKS, body_of(), DEPENDS_ON, die(), fm(), ISSUE_NUMBER, ISSUE_TITLE, link_list() (+3 more)

### Community 151 - "Production hardening for Neon Functions"
Cohesion: 0.22
Nodes (9): Choose the caller shape, Function Triggers only, Limit authenticated application work, Native URL, Preserve existing clients, Production hardening for Neon Functions, Public consumers through a Worker, Reject these (+1 more)

### Community 152 - "Scorer"
Cohesion: 0.27
Nodes (6): Factor, Any, Job, First 'N years' phrase that sits next to the word 'experience'., Scorer, years_asked()

### Community 153 - "Mastra agents with Mastra Studio observability"
Cohesion: 0.25
Nodes (8): 1. Define the agent against the Neon AI Gateway, 2. Wire observability to Mastra Studio, 3. Structured output through the gateway, 4. Create the Mastra project + token with the CLI, 5. Pass the creds via `neon.ts` (third-party env), 6. Verify, Further reading, Mastra agents with Mastra Studio observability

### Community 154 - "Shipping native binaries with a Function"
Cohesion: 0.25
Nodes (7): `bundler: "none"`: ship a prebuilt directory, Custom `bundler`: return the file map, `externalPackages`: npm packages with a Node addon, Shipping native binaries with a Function, Size limits, Standalone executables, The runtime a binary lands on

### Community 155 - "Server-sent events (SSE) on Neon Functions"
Cohesion: 0.25
Nodes (7): Caveats, Client, Minimal SSE endpoint (no framework), Push to every client, across isolates, Server-sent events (SSE) on Neon Functions, Wire format (just text), With Hono

### Community 157 - "AI SDK agents on Neon Functions"
Cohesion: 0.29
Nodes (7): 1. Declare the gateway and the function, 2. The handler: stream a tool-calling agent, 3. Generate images and persist them, 4. Call it directly from the client (don't proxy the stream), 5. Run and deploy, AI SDK agents on Neon Functions, Further reading

### Community 158 - "breakdown.ts"
Cohesion: 0.27
Nodes (10): ScoreBar(), Factor, FACTOR_ORDER, factorFrom(), isObj(), LABELS, num(), parseBreakdown() (+2 more)

### Community 159 - "MCP servers on Neon Functions"
Cohesion: 0.33
Nodes (6): Authenticating the server, MCP servers on Neon Functions, Option 1 — OAuth via the Better Auth MCP plugin (best for third-party clients), Option 2 — API key or session JWT via self-hosted Better Auth (simplest), Testing, The server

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
Cohesion: 0.07
Nodes (63): LogCaptureFixture, call_with_retry(), _cause(), _clip(), _delay(), describe_sheets_error(), _error_reasons(), http_status() (+55 more)

### Community 165 - "Profile Switch Visibility Investigation Report"
Cohesion: 0.18
Nodes (10): Conclusions, Evidence Summary, Profile Switch Visibility Investigation Report, Q1 — Backend Profile Definition: Are Both Profiles Marked Active?, Q2 — Frontend Profile Switcher: Which Component Renders It?, Q3 — Is There Any Filtering Logic That Would Hide a Profile?, Q4 — Are Both Profiles Present in the Data Source the Dashboard Consumes?, Q5 — Is There Any Frontend State That Gates Which Profiles Are Shown? (+2 more)

### Community 167 - "DB Audit W1 — Secret Scanning, Preview Sweep, Weekly Verified Backup Implementation Plan"
Cohesion: 0.12
Nodes (15): DB Audit W1 — Secret Scanning, Preview Sweep, Weekly Verified Backup Implementation Plan, Dependency gate: Wave 0 is only partially complete, Execution handoff, File Structure, Global Constraints, Review Focus, Self-review, Task 1: Enforce secret scanning in CI (issue task 6) (+7 more)

### Community 168 - "calibrate.py"
Cohesion: 0.33
Nodes (8): agreement_report(), Path, Calibration helpers (doc 06): label about 30 real jobs, then compare with the…, Newest first, spread across tiers so every tier gets looked at., read_labels(), select_for_labeling(), write_label_sheet(), test_calibration_export_and_report()

### Community 169 - "SchemaError"
Cohesion: 0.20
Nodes (20): _board_entries(), GreenhouseAdapter, Return (token, company name) pairs, skipping invalid tokens., HimalayasAdapter, Response did not have the expected overall shape., SchemaError, Any, map_all() (+12 more)

### Community 170 - "PostgreSQL Audit — job-scraper (Neon Free Tier)"
Cohesion: 0.20
Nodes (10): A. Executive summary, B. Application and database context, Branch and endpoint re-check — 2026-12-07, C. Six-pillar matrix, F. Neon Free implementation plan, G. Verification checklist, H. Final recommendations, I. Limitations and unverified items (+2 more)

### Community 171 - "Security"
Cohesion: 0.22
Nodes (9): SEC-01 — The dashboard's database role is verified, SEC-02 — No row-level security, SEC-03 — Database accepts public connections; no network restriction available on Free, SEC-04 — `ssl=off` on the compute node is expected, not a finding, SEC-05 — No statement, lock, or idle-in-transaction policy for application roles, SEC-06 — Secret scanning is configured but not enforced, SEC-07 — Publisher secret is correctly scoped, SEC-08 — No credential rotation or inventory record (+1 more)

### Community 172 - "migrate.py"
Cohesion: 0.07
Nodes (48): Node, _accept(), _applied(), _backfill(), _checksum(), ChecksumMismatch, _connect(), _dsn_host() (+40 more)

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

### Community 177 - "wave-3.md"
Cohesion: 0.25
Nodes (7): Acceptance criteria, Dependencies, Goal, Human in the loop, Notes, Spec, Tasks

### Community 178 - "wave-4.md"
Cohesion: 0.25
Nodes (7): Acceptance criteria, Dependencies, Goal, Human in the loop, Notes, Spec, Tasks

### Community 179 - "wave-5.md"
Cohesion: 0.22
Nodes (8): Acceptance criteria, Dependencies, Goal, Human in the loop, Notes, Pending operator actions, Spec, Tasks

### Community 180 - "test_migrate.py"
Cohesion: 0.08
Nodes (37): requires_db, applied(), Connection, fixture, MonkeyPatch, parametrize, Path, Unit and integration tests for scripts/migrate.py (Task 12). The unit tests are… (+29 more)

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

### Community 187 - "neon_branch_sweep.sh"
Cohesion: 0.53
Nodes (4): classify(), collect_branches(), delete_branch(), neon_branch_sweep.sh script

### Community 188 - "Clock"
Cohesion: 0.40
Nodes (3): Clock, fixture, tg()

### Community 189 - "check_source"
Cohesion: 0.17
Nodes (24): check_source(), CheckResult, format_check(), Any, ClientFactory, datetime, Path, (extension, text) for a captured response: personal data removed, a few items… (+16 more)

### Community 190 - "test_db_health.py"
Cohesion: 0.15
Nodes (24): check(), Unit tests for scripts/db_health.py (Task 11). `check()` is pure: ages are…, test_a_missing_branch_count_skips_that_check(), test_a_missing_compute_figure_skips_that_check(), test_a_missing_egress_figure_skips_that_check(), test_age_exactly_at_the_limit_is_not_stale(), test_age_just_past_the_limit_is_stale(), test_branch_count_at_the_cap_is_critical() (+16 more)

### Community 191 - "build_parser"
Cohesion: 0.53
Nodes (6): ArgumentParser, _add_profile_args(), _add_settings_arg(), _add_storage_args(), build_parser(), `--profiles` is the profiles.yaml path. `--for` picks one profile for single-…

### Community 192 - "brief.py"
Cohesion: 0.32
Nodes (7): _breakdown(), _bullets(), find_row(), Any, Markdown job brief for CV and cover-letter help (FR-10). Built from the stored…, Exact job_id, or a unique prefix., render_brief()

### Community 194 - "FakeBook"
Cohesion: 0.12
Nodes (13): create_tab(), find_tab(), tab(), FormatFailsOnceBook, Fails the Dash_Jobs format call once, after its header row was written., Dash_Jobs is formatted on the first pass, then deleted before the replay., TabVanishesBeforeRetryBook, FakeBook (+5 more)

### Community 195 - "Lakebase Postgres Branching"
Cohesion: 0.10
Nodes (19): Beta Support Guidance (Mandatory), Branch Type Decision, Branching in CI/CD, Create a Normal Branch (Preferred for Real-Data Migration Testing), Create a Schema-Only Branch (Beta, Sensitive Data), Example 1: Migration testing with realistic data, Example 2: Sensitive data development workflow, Examples (+11 more)

### Community 197 - "publish_cli.py"
Cohesion: 0.16
Nodes (17): check_guard(), _publish_guard(), guard(), datetime, `python main.py publish` logic. The CLI/runner is the only place that wires…, Bind what the guard needs so `replace_jobs` can call it with just the locked…, GuardError, RuntimeError (+9 more)

### Community 198 - "SourceRun"
Cohesion: 0.16
Nodes (10): One source's outcome in one run. The Health tab keeps these to spot trends (doc…, SourceRun, Record one row per source for this run (the Health tab)., All rows of 'jobs', 'excluded', 'runs' or 'health' as header-name dictionaries., Health history, newest first., _int(), Rebuild a history record. Rows that cannot be read are skipped, not guessed., row_to_source_run() (+2 more)

### Community 199 - "timedelta"
Cohesion: 0.25
Nodes (13): CaptureFixture, MonkeyPatch, test_main_counts_branches_when_the_api_credentials_are_set(), test_main_exits_one_and_names_the_stale_profile(), test_main_fails_loudly_when_the_query_fails(), test_main_fails_when_a_configured_branch_check_fails(), test_main_fails_when_a_configured_usage_check_fails(), boom() (+5 more)

### Community 200 - "conftest.py"
Cohesion: 0.23
Nodes (10): _fast_retries(), make_client(), factory(), now(), datetime, fixture, MonkeyPatch, Retries are still exercised, but tests must not wait out the real backoff. (+2 more)

### Community 201 - "Timeout baseline — role ceilings for `jobs_reader` and `jobs_publisher`"
Cohesion: 0.15
Nodes (12): Caveats, Live enforcement check — 2026-12-07, Live measurement and sign-off (operator checklist), Local dry run — 2026-12-07 (not the live number), Local enforcement check — 2026-12-07, Measurement procedure, Provisional ceilings, Publisher ceiling (+4 more)

### Community 202 - "logging.py"
Cohesion: 0.22
Nodes (8): LogRecord, JsonFormatter, JSON logging with a redaction filter (doc 07, doc 11)., Strips query strings, tokens and registered secret values from messages., One JSON object per line. Extra context goes in `ctx`., Configure the root logger once. Logs go to stderr so stdout stays clean., RedactionFilter, setup_logging()

### Community 203 - "db_health.py"
Cohesion: 0.24
Nodes (11): _branch_count(), check(), main(), _project_usage(), datetime, Database health checks for the daily publish (Task 11, audit MON-01/MON-02).…, Return each profile's publish age and the current database size in bytes., Count branches across every page of the Neon API v2 branch listing. (+3 more)

### Community 204 - "test_helpers.py"
Cohesion: 0.23
Nodes (11): Any, parametrize, test_csv_formula_prefix(), test_html_to_text_strips_tags_and_scripts(), test_parse_date_variants(), test_pii_keeps_salaries(), test_pii_removed(), test_redaction_filter() (+3 more)

### Community 205 - "Postgres Egress Optimizer"
Cohesion: 0.18
Nodes (10): Check if pg_stat_statements is available, Diagnostic queries, Further Reading, Handle empty stats, Interpret the results, Neon Infrastructure as Code (`neon.ts`), Postgres Egress Optimizer, Step 1: Diagnose (+2 more)

### Community 206 - "test_branch_pagination_cursor_is_url_encoded"
Cohesion: 0.18
Nodes (3): test_branch_pagination_cursor_is_url_encoded(), test_project_usage_returns_cu_hours_and_egress_bytes(), fake_urlopen()

### Community 207 - "neon/SKILL.md"
Cohesion: 0.20
Nodes (5): Auth, Branch-first dev flow in depth, How checkout composes with neon.ts, Opting out of local env vars, Small static pages on a `public_read` bucket

### Community 208 - "Getting started with Neon: skills, CLI, MCP, and linking"
Cohesion: 0.20
Nodes (10): 1. Install the Neon CLI, 2. Install the Neon MCP Server, 3. Install Neon Agent Skills, 4. Link Your Project and Get Started, Bootstrap a New Project, Combined setup: `neon init`, Getting started with Neon: skills, CLI, MCP, and linking, Installing the Right Skill (+2 more)

### Community 209 - "Recovery targets and restore procedure — job-scraper (Neon Free Tier)"
Cohesion: 0.20
Nodes (10): 1. Recovery targets, 2.1 Point-in-time restore (within the 6-hour window), 2.2 Restore from the weekly dump (older than 6 hours), 2.3 Teardown of the outstanding Wave 0 drill, 2. Restore procedures, 3. Credential rotation runbook (four steps), 4. Residual risks accepted here, Accepted data loss per profile (+2 more)

### Community 210 - "The `publish` command"
Cohesion: 0.22
Nodes (9): CLI, Guards, Refresh transaction, Rules for what gets published (in order), Secret, The `publish` command, When the pipeline has stopped running, Where the code goes (+1 more)

### Community 211 - "2026-11-26 — GitHub Actions artifact restored into a fresh Neon branch"
Cohesion: 0.25
Nodes (8): 2026-11-06 — local dump/restore round trip, 2026-11-26 — GitHub Actions artifact restored into a fresh Neon branch, Cleanup, Parity: restored branch vs live `drill/2026-11-02`, Recovery baseline — dump and restore evidence, The restore target was genuinely empty, What this does not prove, Where the artifact came from

### Community 212 - "test_schema_dump.py"
Cohesion: 0.39
Nodes (7): CompletedProcess, Argument-handling tests for scripts/schema_dump.sh (no database needed).…, run(), test_empty_argument_exits_2(), test_missing_argument_exits_2(), test_pooled_host_is_refused(), test_pooler_in_the_password_does_not_trigger_the_refusal()

### Community 213 - "Example `neon.ts`"
Cohesion: 0.29
Nodes (6): Branch configuration, Example `neon.ts`, Function env and `neon deploy`, `neon.ts` in depth, Provision services with neon config, Type-safe config: invalid setups don't compile

### Community 214 - "Query plans and index usage — after remediation"
Cohesion: 0.29
Nodes (7): 1. List page — `sort=score`, no filters, 2. Count for the same filter set, 3. Full-text search — `q=engineer`, 4. Deadline sort (the other sort allowlist entry), 5. Index usage at capture time, 6. Validity and revisit, Query plans and index usage — after remediation

### Community 215 - "Security decisions — job-scraper (Neon Free Tier)"
Cohesion: 0.29
Nodes (7): 1. No row-level security (SEC-02) — accepted, 2. No network allowlisting (SEC-03) — accepted, plan-limited, 3. `ssl = off` on the compute node (SEC-04) — correct, not a finding, 4. No foreign key between `publish_meta` and `jobs` (INT-02) — accepted, 5. Database role split (SEC-01, SEC-07) — implemented, 6. Accepted risks recorded, not defects, Security decisions — job-scraper (Neon Free Tier)

### Community 216 - "test_project_usage_rejects_unusable_payloads"
Cohesion: 0.29
Nodes (4): Any, parametrize, test_main_rejects_non_positive_limits(), test_project_usage_rejects_unusable_payloads()

### Community 217 - "Reset from Parent"
Cohesion: 0.33
Nodes (6): CLI usage, Console and API usage, Hard constraints and blockers, Reset from Parent, What it does, When to recommend it

### Community 218 - "Step 3: Fix"
Cohesion: 0.33
Nodes (6): Application-side aggregation, High-frequency queries on static data, JOIN duplication, Missing pagination, Step 3: Fix, Unused columns (SELECT \*)

### Community 220 - "fixture"
Cohesion: 0.33
Nodes (6): extractor(), filters(), profile(), fixture, scorer(), scoring()

### Community 221 - "Schema"
Cohesion: 0.40
Nodes (5): Migration procedure, `migrations/001_init.sql`, `migrations/002_roles.sql`, Schema, Which branch each connection string uses (verified 2026-12-07)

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

## Knowledge Gaps
- **943 isolated node(s):** `dynamic`, `font`, `metadata`, `viewport`, `dynamic` (+938 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1507 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **24 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Storage` connect `Storage` to `pipeline.py`, `SourceRun`, `jobscraper/dashboard.py`, `load_runtime_settings`, `google_sheets.py`, `PostgresStorage`, `SQLiteStorage`, `notify.py`, `StorageError`, `cli.py`, `DashboardTable`?**
  _High betweenness centrality (0.016) - this node is a cross-community bridge._
- **Why does `StorageError` connect `StorageError` to `FakeBook`, `FakeAPIError`, `pipeline.py`, `google_sheets.py`, `Worksheet`, `SQLiteStorage`, `HttpClient`, `PostgresStorage`, `run_publish`, `FakeNotifier`, `notify.py`, `cli.py`, `TelegramNotifier`?**
  _High betweenness centrality (0.010) - this node is a cross-community bridge._
- **Why does `GoogleSheetsStorage` connect `StorageError` to `FakeBook`, `Worksheet`, `google_sheets.py`, `Storage`, `SourceRun`, `test_dashboard.py`, `test_retention.py`, `NeonError`, `cli.py`, `DashboardTable`?**
  _High betweenness centrality (0.009) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `FakeAPIError` (e.g. with `FormatFailsOnceBook` and `TabVanishesBeforeRetryBook`) actually correct?**
  _`FakeAPIError` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Are the 30 inferred relationships involving `StorageError` (e.g. with `cmd_brief()` and `cmd_calibrate()`) actually correct?**
  _`StorageError` has 30 INFERRED edges - model-reasoned connections that need verification._
- **Are the 25 inferred relationships involving `GoogleSheetsStorage` (e.g. with `build_storage()` and `cmd_publish()`) actually correct?**
  _`GoogleSheetsStorage` has 25 INFERRED edges - model-reasoned connections that need verification._
- **Are the 19 inferred relationships involving `SQLiteStorage` (e.g. with `DashboardTable` and `StorageError`) actually correct?**
  _`SQLiteStorage` has 19 INFERRED edges - model-reasoned connections that need verification._