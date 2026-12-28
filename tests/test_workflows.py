"""Static checks that keep the workflows inside the rules in docs 08, 09 and 11.

These read the YAML only. They never run a workflow and never touch the network.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pytest
import yaml

ROOT = Path(__file__).parent.parent
WORKFLOWS = sorted((ROOT / ".github" / "workflows").glob("*.yml"))
SHA = re.compile(r"[0-9a-f]{40}")
# ANY expression inlined into a `run:` body is a script-injection vector. GitHub
# substitutes expressions into the script before bash parses it, and git allows a branch
# name to contain $(...) and backticks, so an inlined github.ref_name would be executed.
# Pass the value through the step's `env:` and reference the variable instead.
EXPRESSION_IN_SHELL = re.compile(r"\$\{\{[^}]*\}\}")
DAILY_SECRET_STEPS = {
    "Run",
    "Alert on failure",
    "Database health",
    "Ping dead-man's switch",
    "Ping dead-man's switch on failure",
    "Publish to Neon",
}
# Every workflow in the directory has to be listed here. Adding a file to
# .github/workflows without adding it to this set is what fails, so a workflow can never
# reach a merge unread.
REVIEWED_WORKFLOWS = {
    "ci.yml",
    "cleanup-neon-preview.yml",
    "daily.yml",
    "db-backup.yml",
    "deploy.yml",
    "preview.yml",
}
# Workflow-level permissions stay `contents: read` everywhere. A job may ask for extra
# read scopes only when it is listed here and only for the API access it really performs.
JOB_PERMISSION_EXCEPTIONS = {
    ("ci.yml", "secrets"): {"contents": "read", "pull-requests": "read"},
    ("cleanup-neon-preview.yml", "sweep"): {"contents": "read", "pull-requests": "read"},
}


def load(name: str) -> dict[str, Any]:
    res = yaml.safe_load((ROOT / ".github" / "workflows" / name).read_text(encoding="utf-8"))
    return res if isinstance(res, dict) else {}


def triggers(doc: dict[str, Any]) -> dict[str, Any]:
    # YAML 1.1 resolves a bare `on:` to the boolean True, so a workflow that does not quote
    # the key parses under `True` rather than "on". Accept either, or every trigger
    # assertion below silently compares against an empty dict and passes for the wrong
    # reason -- which is how `pull_request_target` went unguarded in three of four files.
    on = doc.get("on", doc.get(True))
    return on if isinstance(on, dict) else {}


def steps(doc: dict[str, Any]) -> list[dict[str, Any]]:
    return [s for job in doc["jobs"].values() for s in job["steps"]]


def test_workflow_files_exist() -> None:
    found = {p.name for p in WORKFLOWS}
    unreviewed = sorted(found - REVIEWED_WORKFLOWS)
    assert not unreviewed, f"workflow(s) present but not reviewed here: {unreviewed}"
    assert {"ci.yml", "daily.yml"} <= found, "ci.yml and daily.yml must exist"


def test_every_action_is_pinned_to_a_commit_sha() -> None:
    problems = []
    for path in WORKFLOWS:
        for step in steps(yaml.safe_load(path.read_text(encoding="utf-8"))):
            uses = step.get("uses")
            if not uses or uses.startswith("./"):
                continue
            _, _, ref = uses.partition("@")
            if not SHA.fullmatch(ref) or ref == "0" * 40:
                problems.append(f"{path.name}: {uses}")
    assert not problems, (
        "Actions must be pinned to a full commit SHA (doc 08). Run `python scripts/pin_actions.py` "
        "with network access and commit the result. Unpinned: " + "; ".join(problems)
    )


def test_least_privilege_and_no_dangerous_triggers() -> None:
    for path in WORKFLOWS:
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        assert doc["permissions"] == {"contents": "read"}, path.name
        assert "pull_request_target" not in triggers(doc), path.name
        for job_id, job in doc["jobs"].items():
            if "permissions" in job:
                expected = JOB_PERMISSION_EXCEPTIONS.get((path.name, job_id), {"contents": "read"})
                assert job["permissions"] == expected, f"{path.name}:{job_id}"
            assert 0 < job["timeout-minutes"] <= 20, path.name


def test_only_allowlisted_jobs_may_read_pull_requests() -> None:
    # A per-job permission is the one place a workflow can widen its own grant, so the
    # exception list is the complete allowlist and nothing may widen it silently.
    for path in WORKFLOWS:
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        for job_id, job in doc["jobs"].items():
            granted = job.get("permissions", doc["permissions"])
            if "pull-requests" in granted:
                assert (path.name, job_id) in JOB_PERMISSION_EXCEPTIONS, f"{path.name}:{job_id}"
                assert granted["pull-requests"] == "read", f"{path.name}:{job_id}"


def test_the_secret_scan_runs_on_every_pull_request() -> None:
    # A paths: filter (or an `if:`) would let a secret-bearing commit reach main without
    # the gate ever running, which is the exact failure SEC-06 describes.
    doc = load("ci.yml")
    job = doc["jobs"]["secrets"]
    assert "if" not in job
    assert "needs" not in job
    # A per-SHA, non-cancelling override keeps a fast follow-up push from cancelling a
    # scan mid-run: the workflow-level group cancels in progress, which would leave the
    # cancelled commit unscanned while the gate still looked green.
    assert job["concurrency"] == {
        "group": "secrets-${{ github.sha }}",
        "cancel-in-progress": False,
    }
    # Assert the trigger exists before inspecting its shape: a null/absent `pull_request`
    # key would slip through the old `isinstance(..., dict)` guard and silently disable
    # the gate altogether.
    pull_request = triggers(doc)["pull_request"]
    if isinstance(pull_request, dict):
        assert "paths" not in pull_request
        assert "paths-ignore" not in pull_request


def test_checkout_does_not_persist_credentials() -> None:
    for path in WORKFLOWS:
        for step in steps(yaml.safe_load(path.read_text(encoding="utf-8"))):
            if str(step.get("uses", "")).startswith("actions/checkout@"):
                assert step["with"]["persist-credentials"] is False, path.name


def test_untrusted_inputs_never_reach_the_shell_directly() -> None:
    for path in WORKFLOWS:
        for step in steps(yaml.safe_load(path.read_text(encoding="utf-8"))):
            assert not EXPRESSION_IN_SHELL.search(str(step.get("run", ""))), (
                f"{path.name}: {step.get('name')} inlines a ${{{{ }}}} expression into the "
                "shell; pass it through the step's env: instead"
            )


def test_secrets_only_appear_in_step_env_of_the_expected_steps() -> None:
    daily = load("daily.yml")
    assert "secrets." not in json.dumps(daily.get("env", {}))
    for job in daily["jobs"].values():
        assert "secrets." not in json.dumps(job.get("env", {}))
        for step in job["steps"]:
            assert "secrets." not in json.dumps(step.get("with", {})), step.get("name")
            assert "secrets." not in str(step.get("run", "")), step.get("name")
            if "secrets." in json.dumps(step.get("env", {})):
                assert step["name"] in DAILY_SECRET_STEPS, step["name"]


def test_ci_uses_no_secrets_at_all() -> None:
    assert "secrets." not in (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")


def test_community_secrets_are_scoped_to_the_steps_that_need_them() -> None:
    # The two community secrets are consumed by different phases, so they do not share a
    # step list. Chat ids are resolved indirectly, by name, from the profile config
    # (config/profiles.yaml -> chat_id_env) and only when building notifiers, which happens
    # during Run. `python main.py publish` just refreshes the read-only Neon copy from the
    # Sheet: it needs the sheet id and can never need a chat id.
    expected = {
        "GOOGLE_SHEET_ID_JUMALAW98": ["Run", "Publish to Neon"],
        "TELEGRAM_CHAT_ID_JUMALAW98": ["Run"],
    }
    daily = load("daily.yml")
    found_in: dict[str, list[str]] = {name: [] for name in expected}
    for job in daily["jobs"].values():
        for step in job["steps"]:
            env_text = json.dumps(step.get("env", {}))
            for name in expected:
                if name in env_text:
                    found_in[name].append(step["name"])
    for name, step_names in found_in.items():
        assert step_names == expected[name], f"{name} in {step_names}"


def test_daily_schedule_matches_the_plan() -> None:
    doc = load("daily.yml")
    on = triggers(doc)
    assert "workflow_dispatch" in on
    crons = [item["cron"].split() for item in on["schedule"]]
    assert sorted(c[1] for c in crons) == ["13", "3"]  # 06:xx and 16:xx EAT
    assert all(c[2:] == ["*", "*", "*"] and c[0].isdigit() for c in crons)
    assert all(int(c[0]) != 0 for c in crons), (
        "avoid the top of the hour, when GitHub delays cron most"
    )


def test_manual_runs_can_rebuild_just_the_dashboard() -> None:
    options = triggers(load("daily.yml"))["workflow_dispatch"]["inputs"]["mode"]["options"]
    assert options == ["normal", "no-notify", "dry-run", "dashboard", "publish"]
    assert "dashboard)" in (ROOT / "scripts" / "ci_run.sh").read_text(encoding="utf-8")


def test_daily_runs_never_overlap_and_are_time_boxed() -> None:
    doc = load("daily.yml")
    assert doc["concurrency"]["group"]
    assert doc["concurrency"]["cancel-in-progress"] is False
    job = doc["jobs"]["run"]
    assert job["timeout-minutes"] == 15
    assert next(s for s in job["steps"] if s["name"] == "Run")["timeout-minutes"] < 15


def test_daily_installs_only_from_hashed_requirements() -> None:
    install = next(s for s in steps(load("daily.yml")) if s["name"].startswith("Install"))
    assert "--require-hashes" in install["run"]
    assert "requirements.txt" in install["run"]


def test_daily_failure_alert_and_dead_mans_switch() -> None:
    by_name = {s["name"]: s for s in steps(load("daily.yml"))}
    alert, ping = by_name["Alert on failure"], by_name["Ping dead-man's switch"]
    assert alert["if"] == "failure()"
    assert alert.get("continue-on-error") is True
    assert ping["if"] == "success()"
    assert "ci_alert" not in alert["run"], "the alert must work even if checkout failed"
    assert "--config -" in alert["run"]
    assert "TELEGRAM_BOT_TOKEN}" in alert["run"]
    assert "${TELEGRAM_BOT_TOKEN}" not in alert["run"].split("<<EOF")[0], (
        "token must not be on the command line"
    )
    fail_ping = by_name["Ping dead-man's switch on failure"]
    assert fail_ping["if"] == "failure()"
    assert "/fail" in fail_ping["run"]
    assert by_name["Keep debugging files"]["if"] == "always()"


def test_database_health_runs_between_publish_and_the_failure_alert() -> None:
    # Freshness, storage and branch-cap checks are a publish postcondition: they read the
    # rows Publish just wrote. `always()` keeps them running when Publish itself failed, and
    # the install guard keeps them from running against missing dependencies.
    daily = load("daily.yml")
    names = [step["name"] for step in steps(daily)]
    assert names.index("Publish to Neon") < names.index("Database health")
    assert names.index("Database health") < names.index("Alert on failure")

    health = next(step for step in steps(daily) if step["name"] == "Database health")
    assert health["if"] == "${{ always() && steps.install.outcome == 'success' }}"
    assert health["timeout-minutes"] == 3
    assert health["run"] == (
        "python scripts/db_health.py --max-age-hours 26 --max-branches 8 "
        "--max-storage-mb 700 --max-cu-hours 100 --max-transfer-gb 5 --fail-on-warning"
    )
    assert set(health["env"]) == {
        "NEON_DATABASE_URL_PUBLISHER",
        "NEON_API_KEY",
        "NEON_PROJECT_ID",
    }
    assert all(str(value).startswith("${{ secrets.") for value in health["env"].values())


def test_production_preflight_receives_the_database_url_it_checks() -> None:
    # verify_vercel_project.sh secrets reads DATABASE_URL from the environment, and a
    # step-level secret exists only in the steps that name it. Declaring it on Deploy
    # alone leaves the preflight with an empty value, so it reports "not set" while the
    # secret is perfectly fine.
    doc = load("deploy.yml")
    check = next(s for s in steps(doc) if s["name"] == "Check required deploy variables")
    assert check["env"]["DATABASE_URL"] == "${{ secrets.DATABASE_URL }}"
    # Scoped to the step, not the job: job-level env reaches install/build, which must
    # not see the database (see the comment on the job's env block).
    assert "DATABASE_URL" not in doc["jobs"]["deploy-production"]["env"]


def test_previews_never_use_a_static_or_production_database() -> None:
    # Production keeps its own DATABASE_URL and must never learn about previews.
    deploy = json.dumps(load("deploy.yml"))
    assert "secrets.DATABASE_URL" in deploy
    assert "DATABASE_URL_PREVIEW" not in deploy
    assert "NEON_BRANCH_NAME" not in deploy
    assert "preview/" not in deploy

    preview = load("preview.yml")
    text = json.dumps(preview)
    # The old static preview secret and the -e override are gone: previews get their
    # DATABASE_URL from the Neon integration, scoped to a branch created per deployment.
    assert "DATABASE_URL_PREVIEW" not in text
    assert "secrets.DATABASE_URL" not in text
    assert '-e "DATABASE_URL=' not in text
    assert "DATABASE_URL" not in preview["jobs"]["deploy-preview"]["env"]

    by_name = {s["name"]: s for s in steps(preview)}
    # Fail-closed preflight: no static URL in GitHub, none in Vercel's Preview environment.
    assert "preview-secrets" in by_name["Check required deploy variables"]["run"]
    assert "preview-env" in by_name["Check Vercel's Preview environment"]["run"]
    # The deployment is only published if Neon actually created its branch. A missing
    # branch means the preview would fall back to a project-wide Preview DATABASE_URL.
    verify = by_name["Verify the preview is isolated on a Neon branch"]
    assert verify["env"]["NEON_BRANCH_NAME"] == "preview/${{ github.head_ref }}"
    assert verify["run"].endswith("neon_preview_branch.sh verify")
    # And a deployment that cannot be verified is taken down, not left serving.
    teardown = by_name["Remove an unverified preview deployment"]
    assert "vercel remove" in teardown["run"]
    # A preview that could not be verified may be reading the Preview database, so removal
    # is retried, and a final failure fails the job rather than leaving it live with only a
    # warning in the log.
    assert "for attempt in" in teardown["run"]
    assert "exit 1" in teardown["run"]


def test_preview_deploys_are_identifiable_as_git_previews() -> None:
    # Neon names the branch from githubCommitRef. Without these metadata flags a CLI
    # deployment is not a Git preview, so the branch would be preview/HEAD and the
    # cleanup workflow would never find it.
    deploy = next(s for s in steps(load("preview.yml")) if s["name"] == "Deploy")
    assert "--meta githubDeployment=1" in deploy["run"]
    assert '--meta "githubCommitRef=$BRANCH_NAME"' in deploy["run"]

    pull = next(
        s for s in steps(load("preview.yml")) if s["name"] == "Pull Vercel project settings"
    )
    assert '--git-branch="$BRANCH_NAME"' in pull["run"]


def test_preview_deploy_skips_dependabot_pull_requests() -> None:
    # Dependabot-authored PRs cannot read repository Actions secrets, so previews fail
    # the secret preflight. Skip them at the job level while keeping the fork guard; do
    # not copy deploy secrets into Dependabot. Check PR author too: a maintainer-triggered
    # synchronize/reopened event on a Dependabot-authored PR would otherwise run with
    # repository secrets.
    condition = load("preview.yml")["jobs"]["deploy-preview"]["if"]
    assert condition == (
        "github.event.pull_request.head.repo.full_name == github.repository "
        "&& github.actor != 'dependabot[bot]' "
        "&& github.event.pull_request.user.login != 'dependabot[bot]'"
    )


def test_preview_cleanup_deletes_only_the_matching_preview_branch() -> None:
    doc = load("cleanup-neon-preview.yml")
    # Scoped to the per-PR job: the weekly sweep is a separate job with its own
    # credential-bearing step, and this test holds the close-event path to exactly two.
    job = doc["jobs"]["delete-branch"]
    delete = next(s for s in job["steps"] if "neon_preview_branch.sh" in str(s.get("run", "")))
    # The exact command, not merely its tail: an injected extra argument would change
    # what runs under NEON_API_KEY, and this assertion is what holds that line.
    assert delete["run"] == "bash scripts/neon_preview_branch.sh delete"
    assert delete["env"]["NEON_BRANCH_NAME"] == "preview/${{ github.head_ref }}"
    # The delete runs with NEON_API_KEY, so it must execute main-side code. On
    # pull_request:closed the default checkout is the closing PR's ref, which the branch
    # owner controls, so the ref picks main-side content: the merge commit once the PR
    # has merged (by then the PR's own script IS main, so the PR that introduces the
    # script still gets to run it), base.sha on a close without merge.
    checkout = next(s for s in job["steps"] if s.get("uses", "").startswith("actions/checkout"))
    assert checkout["with"]["ref"] == (
        "${{ github.event.pull_request.merged && "
        "github.event.pull_request.merge_commit_sha || github.event.pull_request.base.sha }}"
    )
    # The delete runs with NEON_API_KEY in env scope, so this job should contain nothing
    # but the pinned checkout and the delete: any additional step would be a new
    # credential-bearing path that a review-only-adds-no-risk check cannot see.
    assert [s["name"] for s in job["steps"]] == [checkout["name"], delete["name"]], (
        "the delete-branch job must contain only the checkout and the delete step"
    )
    # The script is the only delete path, and it refuses non-preview names and the
    # project's default branch.
    assert not any("delete-branch-action" in str(s.get("uses", "")) for s in steps(doc))


def test_the_preview_sweep_runs_weekly() -> None:
    # The close event is the only cleanup path for a preview branch, so an orphan from a
    # failed or skipped run is never revisited without this schedule. Monday 04:23 UTC
    # keeps it inside the off-peak window daily.yml already uses.
    doc = load("cleanup-neon-preview.yml")
    assert triggers(doc)["schedule"] == [{"cron": "23 4 * * 1"}]
    job = doc["jobs"]["sweep"]
    # The delete script is despatched with the cleanup API key only on the schedule: a
    # manual `workflow_dispatch` rerun with a stale default-branch selection must not get
    # another credential-bearing delete path.
    assert job["if"] == "github.event_name == 'schedule'"
    assert job["permissions"] == {"contents": "read", "pull-requests": "read"}
    assert 0 < job["timeout-minutes"] <= 20
    checkout = next(s for s in job["steps"] if s.get("uses", "").startswith("actions/checkout"))
    assert checkout["with"]["persist-credentials"] is False
    sweep = next(s for s in job["steps"] if "neon_branch_sweep.sh" in str(s.get("run", "")))
    assert sweep["run"] == "bash scripts/neon_branch_sweep.sh"
    assert sweep["env"]["NEON_API_KEY"] == "${{ secrets.NEON_API_KEY }}"
    assert sweep["env"]["NEON_PROJECT_ID"] == "${{ secrets.NEON_PROJECT_ID }}"
    assert sweep["env"]["GH_TOKEN"] == "${{ github.token }}"
    assert sweep["env"]["GITHUB_REPOSITORY"] == "${{ github.repository }}"
    assert sweep["env"]["CONFIRM_DELETE"] == "1"
    assert doc["permissions"] == {"contents": "read"}
    # The scheduled sweep is the cleanup, not a report: leaving DRY_RUN set would let the
    # branch cap fill while the workflow stayed green.
    assert sweep["env"].get("DRY_RUN", "0") == "0"


def test_db_backup_is_weekly_and_never_overlaps() -> None:
    # Neon Free keeps six hours of PITR, so the weekly artifact is the only copy older
    # than a day. Sunday 04:17 UTC is off the hour (GitHub delays those most) and clear of
    # the daily run at 03:07.
    doc = load("db-backup.yml")
    assert set(triggers(doc)) == {"schedule", "workflow_dispatch"}
    assert triggers(doc)["schedule"] == [{"cron": "17 4 * * 0"}]
    # Two runs must never interleave: both would write backup-YYYYMMDD.dump, and the
    # second rename would replace the dump the first is still verifying.
    assert doc["concurrency"] == {"group": "db-backup", "cancel-in-progress": False}

    job = doc["jobs"]["backup"]
    assert 0 < job["timeout-minutes"] <= 20
    # workflow_dispatch has no branch filter: a job guard keeps a caller-selected
    # branch or tag from ever receiving the production DSN.
    assert job["if"] == (
        "github.ref == format('refs/heads/{0}', github.event.repository.default_branch)"
    )
    by_name = {s["name"]: s for s in job["steps"]}
    # Defence in depth: even if the guard is loosened, the checked-out code that
    # receives the secret is always the reviewed default-branch script.
    assert by_name["Check out"]["with"]["ref"] == ("${{ github.event.repository.default_branch }}")
    dump = by_name["Dump and verify"]
    assert dump["run"] == "bash scripts/db_dump.sh"
    # The direct, non-pooled host: the script refuses a pooled DSN, and the publisher
    # secret is the only credential the dump path may ever use.
    assert dump["env"]["NEON_DATABASE_URL_PUBLISHER"] == (
        "${{ secrets.NEON_DATABASE_URL_PUBLISHER }}"
    )
    assert dump["env"]["DUMP_DIR"] == "backups"

    upload = by_name["Upload the dump"]
    assert upload["with"]["name"] == "db-backup"
    assert upload["with"]["path"].strip() == "backups/backup-*.dump"
    # A backup that produced no file is a failure, not a green run with nothing saved.
    assert upload["with"]["if-no-files-found"] == "error"
    # Eight weeks on GitHub: long enough to cover a mistake found after a holiday, and
    # short enough that the artifacts stay inside the free storage budget.
    assert upload["with"]["retention-days"] == 56


def test_neon_credentials_come_from_the_store_they_are_configured_in() -> None:
    # vars and secrets are separate stores: a project ID added as a secret is invisible
    # to vars.NEON_PROJECT_ID, and the preflight then fails with "not set" even though
    # the value exists. Assert per step: a whole-workflow text search would match a
    # mapping on any step, including one that never hands the value to the script (the
    # branch verifier) that actually needs it.
    for workflow in ("preview.yml", "cleanup-neon-preview.yml"):
        assert "vars.NEON_PROJECT_ID" not in json.dumps(load(workflow)), workflow

    script_step = {
        "preview.yml": "Verify the preview is isolated on a Neon branch",
        "cleanup-neon-preview.yml": "Delete the Neon preview branch",
    }
    for workflow, step_name in script_step.items():
        env = next(s for s in steps(load(workflow)) if s["name"] == step_name)["env"]
        assert env["NEON_API_KEY"] == "${{ secrets.NEON_API_KEY }}", workflow
        assert env["NEON_PROJECT_ID"] == "${{ secrets.NEON_PROJECT_ID }}", workflow


def test_preview_follows_pull_requests_rather_than_raw_branch_pushes() -> None:
    # Previews track review requests, the way the Vercel Git integration does. Keying them
    # to `push` spends a full build on branches nobody is reviewing, and fires a second time
    # when a branch is deleted, where actions/checkout cannot resolve the ref and the run
    # goes red for a branch that was merged and thrown away on purpose.
    on = triggers(load("preview.yml"))
    assert set(on) == {"pull_request"}, "preview.yml must trigger on pull_request only"
    pr = on["pull_request"]
    assert pr["branches"] == ["main"], "previews belong to PRs targeting main"
    # `closed` is deliberately absent: a merge must not build a second time, because
    # deploy.yml is already shipping main to production.
    assert set(pr["types"]) == {"opened", "synchronize", "reopened"}

    # Under pull_request, github.ref is refs/pull/N/merge, so ref_name would read
    # "12/merge" in the step summary instead of the branch name. It has to stay in `env:`
    # rather than be inlined as ${{ }}: git allows a branch name to contain $(...) and
    # backticks, and GitHub substitutes expressions before bash parses the script.
    deploy = next(s for s in steps(load("preview.yml")) if s["name"] == "Deploy")
    assert deploy["env"]["BRANCH_NAME"] == "${{ github.head_ref }}"

    # Production must stay reachable only by pushing to main.
    assert triggers(load("deploy.yml"))["push"]["branches"] == ["main"]


def test_ci_runs_the_checks_doc_11_requires() -> None:
    doc = load("ci.yml")
    text = " ".join(str(s.get("run", "")) for s in steps(doc))
    for command in ("ruff check", "ruff format --check", "mypy src", "pytest", "pip-audit"):
        assert command in text, command

    # Check for --require-hashes in run commands or if the setup-python-env action is used
    has_hashes = "--require-hashes" in text or any(
        s.get("uses") == "./.github/actions/setup-python-env" for s in steps(doc)
    )
    assert has_hashes, (
        "--require-hashes missing from ci.yml (not in run commands and setup-python-env not used)"
    )


def test_dependabot_covers_actions_and_pip() -> None:
    config = yaml.safe_load((ROOT / ".github" / "dependabot.yml").read_text(encoding="utf-8"))
    assert {u["package-ecosystem"] for u in config["updates"]} == {"github-actions", "pip"}


def _requirement_blocks(path: Path) -> list[str]:
    blocks: list[str] = []
    current = ""
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        current += " " + line.rstrip("\\").strip()
        if not line.endswith("\\"):
            blocks.append(current.strip())
            current = ""
    return blocks


@pytest.mark.parametrize("name", ["requirements.txt", "requirements-dev.txt"])
def test_lock_files_are_fully_pinned_with_hashes(name: Any) -> None:
    path = ROOT / name
    if not path.exists():
        pytest.skip(f"{name} not generated yet. Run scripts/lock.sh and commit the result.")
    for block in _requirement_blocks(path):
        if block.startswith("-"):
            continue
        msg = f"{name}: {block[:60]}"
        assert "==" in block, msg
        assert "--hash=sha256:" in block, msg
