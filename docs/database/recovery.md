# Recovery targets and restore procedure — job-scraper (Neon Free Tier)

**Status:** Wave 5 (issue #25, Task 18). Derived from the Wave 0 drill recorded in
[`restore-drill.md`](restore-drill.md), the dump evidence in
[`recovery-baseline.md`](recovery-baseline.md), and one production deployment
recorded below. No production data is reproduced here.

## 1. Recovery targets

| Target | Value | Basis |
|---|---|---|
| **RPO** | **≤ 6 h** if the loss is noticed inside the PITR window; **≤ 7 days only if the most recent weekly dump succeeded and is clean**; otherwise older | Neon Free retains 6 hours of PITR history (`history_retention_seconds = 21600`). The external dump runs weekly (`db-backup.yml`, Sundays 04:17 UTC, 56-day artifact retention). Seven days is the age of the latest successful weekly dump only when the intervening scheduled backup succeeded and contains a clean copy. If that backup fails, the latest successful dump may be nearly 14 days old; if corruption is already present in the newest dump, recovery may require an older clean dump. Do not present seven days as an unconditional worst-case bound. |
| **RTO** | **Not measured end to end.** The measured partial machine time is **8.5 s** (1.995 s restore + 6.544 s routine redeploy), excluding detection, console actions, application repointing, credential/endpoint changes, and a verification publish. |
| **Measured restore duration** | `1.995 s` | `drill-pitr-2026-11-02` (`snap-lively-shape-b5oak5rp`) restored onto `drill/2026-11-02` (`br-muddy-water-b5yy3rz4`), `12:54:04.639Z` → `12:54:06.634Z` |
| **Measured redeploy duration** | `6.544 s` created→ready (`5.589 s` build) | Vercel production deployment of `main` @ `78d91a4`: created `2026-12-08T00:15:14.206Z`, building `00:15:15.161Z`, ready `00:15:20.750Z` |

### How the partial machine time is derived

The Wave 0 drill measured the control-plane restore on its own: **1.995 s**. That
number is *not* an RTO — [`restore-drill.md`](restore-drill.md) says so explicitly,
because time-to-recovery also includes getting the application back onto the
restored database. The 8.5 s figure below is only the sum of two separately
measured machine-time components (a control-plane restore and a routine
production redeploy); it is not a timed incident recovery and must not be
presented as the project's RTO until a single drill includes repointing.

The two measured components are:

| Component | Measured | Source | Date |
|---|---|---|---|
| Control-plane restore of the snapshot onto a branch | `1.995 s` | `restore-drill.md` | 2026-11-02 |
| Production redeploy pointed at the restored branch | `6.544 s` created→ready (`5.589 s` build) | Vercel deployment API | 2026-12-08 |

`1.995 s + 6.544 s = 8.539 s`, recorded as **8.5 s**.

What the 8.5 s partial machine time does **and does not** cover:

- **Covered:** the control-plane restore time and one routine Vercel redeploy
  created→ready time, added together. Nothing else was timed together.
- **Not covered:** *detection*. A human must notice the problem and start the
  restore; the drill did not measure that, so this document does not claim a
  number for it. The monitoring that bounds detection is the freshness and
  threshold alerting in [`verification-log.md`](verification-log.md).
- **Not covered:** *application repointing to the restored branch* — moving or
  creating the read-write endpoint, updating Vercel/GitHub/local connection
  strings, rotating credentials if they were invalidated, redeploying with the
  restored-branch values, and loading the dashboard to prove it works.
- **Not covered:** console-only steps in §2.3 (including the Vercel integration's
  production-branch setting, which no API exposes), parity checks, or a
  verification publish.
- **Not covered:** the dump-restore path in §2.2; no duration has been measured
  for download, empty-database creation, `pg_restore`, parity checks, and
  repointing combined.
- **Not covered:** replaying a publish lost between the restore point and the
  incident. That is governed by the RPO below, not the RTO.

### Accepted data loss per profile

- **`juliet`** and **`jumalaw98`**: up to 6 hours of publish changes (row set,
  `match_score`, `match_tier`, `application_status`, `published_at`) if the loss
  is noticed inside the PITR window; up to 7 days if it is noticed later and only
  the weekly dump is available.
- Job *content* can be rebuilt from the Google Sheet, but `application_status`
  history and `match_score` history cannot — those live only in the database.
  Treat a loss older than the PITR window as a data-loss incident, not a restore
  exercise: the weekly dump restores the system to a working state, not to the
  last publish.

## 2. Restore procedures

### 2.1 Point-in-time restore (within the 6-hour window)

Run from a shell that reads the Neon credential from an environment variable, never
from the command line.

```bash
TS=$(date -u -d '1 hour ago' +%Y-%m-%dT%H:%M:%SZ)
neonctl branches create --name "drill/$(date -u +%Y%m%d)" \
  --parent "$TS" --project-id "$NEON_PROJECT_ID"
```

`--parent` accepts a timestamp for an instant-restore branch; the invalid `--timestamp`
and `--finalize` flags from the MCP restore API are not `neonctl` options. This restores
from the project's default branch (`main`) at `$TS`. While production is still bound to
`drill/2026-11-02`, `main` is stale; to include production writes made before teardown
completes, restore from the drill branch instead via the API (`parent_id` =
`br-muddy-water-b5yy3rz4`, `parent_timestamp` = `$TS`) or complete §2.3 first.

Then, as a read-only role on the new branch:

```sql
SELECT coalesce(j.profile, m.profile) AS profile,
       count(j.job_id) AS live,
       coalesce(m.job_count, 0) AS recorded
FROM jobs j
FULL OUTER JOIN publish_meta m USING (profile)
GROUP BY coalesce(j.profile, m.profile), m.job_count
ORDER BY 1;

SELECT max(published_at) FROM publish_meta;
```

Expected: `live = recorded` for every profile, and `max(published_at)` at or before
the restore point. Re-run both queries once to prove the drill did not mutate the
branch.

**Retain the restored branch after validation.** Do not delete it until production is
reconnected to it. Reconnecting requires, in order:

1. Move or create the read-write endpoint onto the restored branch (Neon console or
   `neonctl endpoints create`/`update`), and record the new endpoint id.
2. Update every connection string that points at the restored data: Vercel production
   `DATABASE_URL` and `DATABASE_URL_UNPOOLED` (and the development pair if used
   locally), the GitHub secret `DATABASE_URL` (because `deploy.yml` passes
   `-e "DATABASE_URL=$DATABASE_URL"` to `vercel deploy`, overriding the project
   variable), and the local git-ignored `.env`.
3. Rotate credentials if they were invalidated by the incident; otherwise reuse the
   existing reader/publisher secrets. If rotated, follow §3 in full.
4. Redeploy production (Vercel) and confirm the dashboard loads and `max(published_at)`
   is at or after the restore point.
5. Re-run the per-profile `live = recorded` query against the deployed dashboard's
   database (as `jobs_reader`) to prove parity survived repointing.
6. Only then delete the temporary branch and any scratch branches; keep the restored
   branch as the new production branch until the next baseline snapshot.

### 2.2 Restore from the weekly dump (older than 6 hours)

1. Download the latest `db-backup` artifact (`backup-YYYYMMDD.dump`).
2. Create a **fresh, empty** database on a throwaway branch (Neon copies the parent's
   data into a new branch, so restoring over an inherited copy makes parity
   meaningless).
3. Restore with `pg_restore --clean --if-exists --no-owner --no-privileges --exit-on-error`.
4. Run the per-profile `live = recorded` query above and confirm parity.
5. **Retain the restored branch after validation.** Do not delete it until
   production is reconnected to it. Reconnecting requires, in order:
   1. Move or create the read-write endpoint onto the restored branch and record the
      new endpoint id.
   2. Update every connection string: Vercel production `DATABASE_URL` and
      `DATABASE_URL_UNPOOLED` (plus the development pair if used locally), the GitHub
      secret `DATABASE_URL`, and the local git-ignored `.env`.
   3. Rotate credentials if they were invalidated; otherwise reuse the existing
      reader/publisher secrets, following §3 if rotated.
   4. Redeploy production and confirm the dashboard loads with `max(published_at)` at
      or after the restore point.
   5. Re-run the per-profile `live = recorded` query as `jobs_reader` to prove parity
      survived repointing.
6. Only then delete the temporary branch and the local dump; delete the credential
   file. Keep the restored branch as production until the next baseline snapshot.

### 2.3 Teardown of the outstanding Wave 0 drill

Production is still bound to `drill/2026-11-02`. Until this is done, `main` stays
frozen and no baseline snapshot can be taken.

1. Pause `daily.yml` (or confirm it is already `disabled_manually`).
2. In the Neon console, set the Vercel integration's **Production branch** to
   `main`, then redeploy. This is the only way to lift the `vercel production
   branch` restriction on the drill branch; no API exposes it.
3. Move the read-write endpoint `ep-ancient-waterfall-b55wkxu3` back to `main` and
   delete the unused endpoint rather than leaving it orphaned.
4. **Re-enable `daily.yml`** (clear the manual disable) **after the endpoint is on
   `main` and before publishing**, so the workflow can be dispatched for the republish.
   Confirm a manual `workflow_dispatch` of `daily.yml` with `mode: publish` succeeds
   (publish summary `"ok": true`, health `"problems": []`).
5. Republish into `main` and verify `max(published_at) >= 2026-11-02T22:18:47.628Z`.
6. Delete the drill branch and snapshot `drill-pitr-2026-11-02`.
7. Create the baseline snapshot `baseline-2026-11-02`.
8. Re-run `db-backup` and re-verify the artifact restores cleanly.

## 3. Credential rotation runbook (four steps)

Rotate at least annually and after any suspected exposure. **Rotate one role at a
time, publisher first, and verify it before touching the reader**, so a failure can
only ever break one surface. Never paste a credential into a shell, terminal, chat,
or workflow input: the Neon, GitHub, and Vercel consoles are the only places these
values are handled. `deploy.yml` receives `DATABASE_URL` by secret expansion inside
the workflow, never as a literal either.

A Neon role has a single password: resetting it invalidates the old one immediately.
That is precisely why the publisher is rotated and verified before the reader is
touched — the dashboard keeps serving on the untouched reader credential the whole
time.

1. **Reset the publisher password in the Neon console.** Copy the new value straight
   into the secret store in step 2; do not type it into a shell. From this moment
   the publish surface is the only broken surface, and it stays broken until step 3
   passes.
2. **Update the GitHub secret (and the Vercel copy).** Set `NEON_DATABASE_URL_PUBLISHER`
   in the repository settings to the new publisher connection string. Vercel
   production also carries a `NEON_DATABASE_URL_PUBLISHER` copy (doc 13); remove that
   unused variable or update it to the new string in the same pass, so the credential
   inventory stays current and no stale copy remains stored. Leave `DATABASE_URL`
   alone — that is the reader.
3. **Verify the publisher before touching the reader.** Dispatch `daily.yml` with
   `mode: publish` and confirm the publish summary line reports `"ok": true` and the
   health step reports `"problems": []`. If either fails, stop: the reader is still
   valid, so the dashboard is unaffected, and the publisher can be reset again.
4. **Rotate the reader, then update all three copies of it.**
   - Reset `jobs_reader` in the Neon console.
   - Update Vercel production `DATABASE_URL` **and** `DATABASE_URL_UNPOOLED` (and the
     development pair, if used locally).
   - Update the GitHub secret `DATABASE_URL` as well: `deploy.yml` passes
     `-e "DATABASE_URL=$DATABASE_URL"` to `vercel deploy`, and that per-deployment
     value overrides the project variable, so a Vercel-only update would be undone by
     the next CLI deploy.
   - Redeploy production and load the dashboard once. If this step fails, the
     dashboard stays down until a new `jobs_reader` password is set and all three
     copies are updated again — a second forward rotation, because the previous
     password is already invalid. Step 3 proved the publisher works, so the publish
     surface remains intact while the reader is repaired.

## 4. Residual risks accepted here

- The 6-hour PITR window is a hard Free-tier ceiling. A loss noticed later than that
  depends on the weekly dump, so the honest worst-case RPO is 7 days, not 24 hours.
- The weekly dump protects the one branch it is pointed at. While production is bound
  to the drill branch, the dump protects the drill branch, not `main`.
- Detection time is outside the measured RTO. The RTO above covers restore and
  redeploy only; how quickly a human notices is bounded by the alerting in
  `daily.yml`, not by the drill.
- Restore commands above are written to be run by a human with console access; they
  are not automated, because the teardown path needs Vercel and Neon console actions
  that no API exposes.
- No credential value, connection string, or real user data is stored in this file.
