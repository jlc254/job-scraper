# Query plans and index usage — after remediation

**Status:** Wave 5 (issue #25). Closes the evidence side of **PERF-01** ("three indexes
have never been used") and item 9/10 of section G of
[`postgresql-audit-report.md`](postgresql-audit-report.md).

**Captured:** 2026-12-09 against target `main` (`br-green-butterfly-b5opvq53`) (production still bound to `drill/2026-11-02` until teardown; see [`recovery.md`](recovery.md) §2.3),
PostgreSQL **18.7**, `jobs` = **169 rows** (`520 kB` heap, `544 kB` GIN index). No
row content is reproduced here — plans only.

The queries are the ones the dashboard actually issues, built by
`frontend/lib/sql.ts::buildListQuery` with `DEFAULT_TIERS =
{top,strong,potential}` and the default `score` sort (`frontend/lib/filters.ts`).

## 1. List page — `sort=score`, no filters

```sql
SELECT job_id, title, … , application_status
FROM jobs
WHERE profile = 'juliet'
  AND match_tier = ANY (ARRAY['top','strong','potential']::text[])
ORDER BY jobs.match_score DESC NULLS LAST, jobs.first_seen DESC, jobs.job_id
LIMIT 25 OFFSET 0;
```

```
Limit  (cost=3.10..50.90 rows=25 width=1723) (actual time=0.175..0.178 rows=25.00 loops=1)
  Buffers: shared hit=31
  ->  Incremental Sort  (cost=3.10..198.15 rows=102 width=1723) (actual time=0.174..0.175 rows=25.00 loops=1)
        Sort Key: match_score DESC NULLS LAST, first_seen DESC, job_id
        Presorted Key: match_score
        Full-sort Groups: 1  Sort Method: quicksort  Average Memory: 82kB  Peak Memory: 82kB
        Buffers: shared hit=31
        ->  Index Scan using jobs_profile_score_idx on jobs  (cost=0.27..194.71 rows=102 width=1723) (actual time=0.050..0.126 rows=30.00 loops=1)
              Index Cond: (profile = 'juliet'::text)
              Filter: (match_tier = ANY ('{top,strong,potential}'::text[]))
              Index Searches: 1
              Buffers: shared hit=31
Planning Time: 0.127 ms
Execution Time: 0.216 ms
```

`jobs_profile_score_idx (profile, match_score DESC)` serves the profile predicate and
supplies `match_score` already ordered, so the sort only re-orders within equal scores
(incremental sort, 82 kB). `match_tier` is evaluated as a filter on the 30 rows the
profile index returns, which is cheaper than adding the tier to the index key at this
size.

## 2. Count for the same filter set

```sql
SELECT count(*)::int AS total
FROM jobs
WHERE profile = 'juliet'
  AND match_tier = ANY (ARRAY['top','strong','potential']::text[]);
```

```
Aggregate  (cost=14.83..14.85 rows=1 width=4) (actual time=0.064..0.064 rows=1.00 loops=1)
  Buffers: shared hit=5
  ->  Index Only Scan using jobs_profile_tier_score_idx on jobs  (cost=0.27..14.58 rows=102 width=0) (actual time=0.022..0.055 rows=97.00 loops=1)
        Index Cond: ((profile = 'juliet'::text) AND (match_tier = ANY ('{top,strong,potential}'::text[])))
        Heap Fetches: 0
        Index Searches: 1
        Buffers: shared hit=5
Planning Time: 0.093 ms
Execution Time: 0.091 ms
```

Index-only scan, zero heap fetches. This is the query `jobs_profile_tier_score_idx`
exists for.

## 3. Full-text search — `q=engineer`

```sql
SELECT job_id, title, … , application_status
FROM jobs
WHERE profile = 'juliet'
  AND match_tier = ANY (ARRAY['top','strong','potential']::text[])
  AND search @@ websearch_to_tsquery('english', 'engineer')
ORDER BY jobs.match_score DESC NULLS LAST, jobs.first_seen DESC, jobs.job_id
LIMIT 25 OFFSET 0;
```

```
Limit  (cost=70.53..70.59 rows=25 width=1723) (actual time=0.549..0.553 rows=25.00 loops=1)
  Buffers: shared hit=395
  ->  Sort  (cost=70.53..70.65 rows=47 width=1723) (actual time=0.548..0.550 rows=25.00 loops=1)
        Sort Key: match_score DESC NULLS LAST, first_seen DESC, job_id
        Sort Method: quicksort  Memory: 92kB
        Buffers: shared hit=395
        ->  Seq Scan on jobs  (cost=0.00..69.23 rows=47 width=1723) (actual time=0.053..0.486 rows=34.00 loops=1)
              Filter: ((search @@ '''engin'''::tsquery) AND (profile = 'juliet'::text) AND (match_tier = ANY ('{top,strong,potential}'::text[])))
              Rows Removed by Filter: 135
              Buffers: shared hit=395
Planning:
  Buffers: shared hit=1
Planning Time: 0.229 ms
Execution Time: 0.590 ms
```

The planner chooses a sequential scan over `jobs_search_idx` here. That is **not** a
defect at 169 rows: the table is one heap page-set of 520 kB and the whole profile
fits in cache, so the seq scan (0.49 ms) beats reading the GIN index and then the heap
for 34 matches. The GIN index is retained — it is the only access path that survives
growth. The cumulative `idx_scan = 2` on `jobs_search_idx` cannot by itself prove
that the selective full-text query shown here used the GIN index; this capture's
plan uses a sequential scan. Confirm GIN usage separately (reset `pg_stat_statements`
or capture statistics around a selective-query test) before attributing the counter.

## 4. Deadline sort (the other sort allowlist entry)

```sql
SELECT job_id, title, … , application_status
FROM jobs
WHERE profile = 'juliet'
  AND match_tier = ANY (ARRAY['top','strong','potential']::text[])
ORDER BY jobs.application_deadline ASC NULLS LAST, jobs.match_score DESC NULLS LAST, jobs.job_id
LIMIT 25 OFFSET 0;
```

```
Limit  (cost=72.92..72.98 rows=25 width=1719) (actual time=0.395..0.399 rows=25.00 loops=1)
  Buffers: shared hit=65
  ->  Sort  (cost=72.92..73.17 rows=102 width=1719) (actual time=0.394..0.396 rows=25.00 loops=1)
        Sort Key: application_deadline, match_score DESC NULLS LAST, job_id
        Sort Method: top-N heapsort  Memory: 107kB
        Buffers: shared hit=65
        ->  Seq Scan on jobs  (cost=0.00..70.04 rows=102 width=1719) (actual time=0.021..0.270 rows=97.00 loops=1)
              Filter: ((profile = 'juliet'::text) AND (match_tier = ANY ('{top,strong,potential}'::text[])))
              Rows Removed by Filter: 72
              Buffers: shared hit=65
Planning Time: 0.122 ms
Execution Time: 0.429 ms
```

Top-N heapsort over 97 rows; 0.43 ms. Same reasoning as search: at this size the planner
prefers the scan plus a small sort.

## 5. Index usage at capture time

`pg_stat_user_indexes` for `jobs` on `main`, same snapshot:

| Index | `idx_scan` | Reading |
|---|---:|---|
| `jobs_pkey` | 2600 | Primary-key lookups (detail pages, publish upserts). |
| `jobs_profile_first_seen_idx` | 123 | `newest` / `oldest` sorts and `found` filter. |
| `jobs_profile_tier_score_idx` | 92 | Count query (index-only). |
| `jobs_profile_score_idx` | 42 | Default `score` sort. |
| `jobs_source_idx` | 22 | `source` filter. |
| `jobs_search_idx` (GIN) | 2 | Full-text search when selective enough. |
| `jobs_deadline_idx` | 0 | Serves ORDER BY `deadline`; the planner skips it at 169 rows (§4). |
| `jobs_skills_idx` (GIN) | 0 | Serves `skills_matched @> ARRAY[…]` (`frontend/lib/sql.ts:52`); no skill-filter traffic yet. |

All eight indexes now have a named query they serve. The two zero-scan indexes are
**explained and retained**, not deleted: both back real UI features, and deleting an
index on evidence of "nobody used this feature during the measurement window" would be
the exact mistake PERF-01 warns against.

## 6. Validity and revisit

- Plans were captured warm (shared buffers populated) and again after a re-plan; the
  chosen paths were identical. Costs and buffer counts move by a few percent between
  runs; the access-path decisions do not.
- **Plans are size-dependent.** At 169 rows several predicates are cheaper as a scan
  than as an index. Re-run this baseline once `jobs` grows past **50 000 rows**, or
  after any change to `ORDER_BY` / `DEFAULT_TIERS`; that is the PERF-01 revisit trigger
  in the audit report.
- The capture branch is `main`, which is production-bound only after the teardown in
  [`recovery.md`](recovery.md) §2.3.
