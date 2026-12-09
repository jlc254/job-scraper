---
title: "DB audit W5 — Recovery targets, rotation runbook, verification log"
labels: db-audit, wave-5, priority:low
milestone: PostgreSQL audit remediation
size: ~3h
depends_on: wave-0, wave-1, wave-2, wave-3, wave-4
blocks:
---

## Goal

Turn the audit from a document into a closed loop: state the recovery targets the
project actually accepts, write down the decisions that were made by default, and
record a pass/fail result for every checklist item so the next audit starts from
evidence instead of guesses.

## Spec

- Report: `docs/database/postgresql-audit-report.md` → BAK-03, SEC-02, SEC-03, SEC-08, plus §G checklist
- Plan: `docs/superpowers/plans/2026-10-29-postgresql-audit-remediation.md` → §Wave 5 (Tasks 18–19)

## Tasks

- [x] **18.** Write `docs/database/recovery.md` (RPO/RTO from the measured drill),
      `docs/database/security-decisions.md` (why no RLS, why no network
      allowlisting, why `ssl=off` on the compute is correct, why no FK), and the
      four-step credential-rotation runbook. Update audit finding **statuses only**.
- [ ] **19.** Execute section G of the report, record every item as `PASS`,
      `FAIL`, or `BLOCKED (reason)` with date and command, list the accepted
      residual risks, and confirm one green scheduled run of `daily.yml`.
      *(Docs half done in `verification-log.md`: 23 PASS, 4 BLOCKED. The blockers
      are the drill teardown (item 23), the dashboard runtime role (item 1), the
      real-login timeout (item 4), and alert delivery (item 20). Item 22 now passes:
      `db_health.py` checks CU-hours and egress as well as size, branch count, and
      freshness. The green scheduled run is outstanding — see "Pending operator
      actions" below.)*

## Acceptance criteria

- `recovery.md` states an RPO and an RTO, where the RTO is derived from the
  duration measured in the Wave 0 drill — not an aspiration.
- The rotation runbook orders the steps so a failure can never leave both the
  publisher and the reader broken, and it never instructs anyone to paste a
  credential into shell history.
- `security-decisions.md` records each accepted risk with its compensating
  control. "Free tier does not offer it" is a constraint, not a control — pair it
  with something that does apply.
- `postgresql-audit-report.md` statuses are updated for closed findings only;
  no finding text is rewritten, and unverified items stay marked
  `Needs verification`.
- `docs/database/verification-log.md` contains one row per section-G item with a
  result and a date. No row contains query output that includes real data.
- One scheduled `daily.yml` run after all changes completes, the publish summary
  line shows `"ok": true`, and the health check reports no problems.

## Human in the loop

Confirming the scheduled run and any console-side residual risk needs your eyes.
The verification log documents what was observed, so it cannot be filled in from
the repository alone.

## Pending operator actions

These are the only things standing between this wave and closure. Each is also a
row or a residual-risk bullet in [`../verification-log.md`](../verification-log.md).

1. **Phase 0 — move Vercel's production branch back to `main`.** Neon Console →
   Integrations → Vercel → Production branch: `main`, then redeploy. No API exposes
   this setting; it is also what releases the `vercel production branch` restriction
   that currently blocks deleting the drill branch and its endpoint.
2. **Move the read-write endpoint (and verify the publisher DSN) to `main` before
   republishing.** Flip Vercel's production branch to `main`, move
   `ep-ancient-waterfall-b55wkxu3` back to `main`, and confirm `NEON_DATABASE_URL_PUBLISHER`
   resolves to `main`. Only then republish into `main` and verify
   `max(published_at) >= 2026-11-02T22:18:47.628Z`. Then delete `drill/2026-11-02`,
   its endpoint, and snapshot `drill-pitr-2026-11-02`; create the `baseline-*`
   snapshot (BAK-01). Deletion is destructive and waits for explicit go-ahead.
3. **One scheduled `daily.yml` run** after the above, kept green: the publish summary
   must print `"ok": true` and the health step `"problems": []`. This is acceptance
   criterion 6 and cannot be produced from the repository. A manual `workflow_dispatch`
   of the health step on this branch already ran green with the real secrets (run
   `48245508740`), so only the scheduled trigger is left.
4. **Items 1, 4, and 20** — dashboard runtime role on `main`, real-login timeout
   enforcement, and alert delivery — each need a deploy, a reader credential, or an
   inbox outside the repo.

## Dependencies

<!-- deps:start -->
<!-- deps:end -->

## Notes

- This wave is a documentation wave only if the earlier waves actually landed.
  Writing a PASS for an unshipped change makes the whole report untrustworthy.
- Anything that could not be verified belongs in the residual-risk list with a
  reason, not quietly omitted.
