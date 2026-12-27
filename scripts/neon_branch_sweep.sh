#!/usr/bin/env bash
# Delete Neon preview branches that outlived their pull request.
#
# Vercel's Neon integration names the branch it creates for a preview deployment
# preview/<git-branch>, and cleanup-neon-preview.yml deletes it when the PR closes. That
# close event is the immediate cleanup path; the weekly sweep catches branches left behind
# when that event failed or was skipped. Neon Free caps the project at ten branches, so a
# handful of orphans is enough to stop new previews from being created.
#
# Usage:
#   NEON_API_KEY=... NEON_PROJECT_ID=... GH_TOKEN=... GITHUB_REPOSITORY=owner/repo \
#     DRY_RUN=1 bash scripts/neon_branch_sweep.sh
#   ... CONFIRM_DELETE=1 bash scripts/neon_branch_sweep.sh
#
# Env contract:
#   NEON_API_KEY    required
#   NEON_PROJECT_ID required
#   GH_TOKEN        required; read-only token for open-pull-request protection
#   GITHUB_REPOSITORY required; owner/repository checked for open pull requests
#   MAX_AGE_DAYS    default 7; a positive integer
#   DRY_RUN         default 0; 1 prints what would be deleted and deletes nothing
#   CONFIRM_DELETE  default 0; must be 1 before any branch is actually deleted
#
# A branch is deleted only when it starts with preview/, is not the default branch, is
# older than MAX_AGE_DAYS, and is not associated with an open pull request. Open PR data
# and the complete branch listing are validated before the first DELETE; either failure
# aborts the sweep. Non-preview branches (including staging) are never eligible.
#
# stdout ends with `deleted=<n> kept=<n>`. Exit 0 on success, 1 on any API/parse error,
# 2 on a usage error.
set -euo pipefail

api="${NEON_API_BASE:-https://console.neon.tech/api/v2}"
project="${NEON_PROJECT_ID:-}"
if [ -z "$project" ]; then
  echo "NEON_PROJECT_ID is required." >&2
  exit 2
fi
api_key="${NEON_API_KEY:-}"
if [ -z "$api_key" ]; then
  echo "NEON_API_KEY is required." >&2
  exit 2
fi
# `-` rather than `:-`: an explicitly empty MAX_AGE_DAYS is an ambiguous configuration
# (usually an unset repository variable interpolated into env), not a request for the
# default. Fail closed instead of silently choosing a deletion threshold for the operator.
max_age="${MAX_AGE_DAYS-7}"
dry_run="${DRY_RUN:-0}"
confirm_delete="${CONFIRM_DELETE:-0}"
github_repository="${GITHUB_REPOSITORY:-}"
github_repository_owner="${github_repository%%/*}"
github_token="${GH_TOKEN:-}"

case "$max_age" in
  '' | *[!0-9]*)
    echo "MAX_AGE_DAYS must be a positive integer, got '$max_age'." >&2
    exit 2
    ;;
esac
# A digit string such as `00` is numerically zero. A zero-day threshold would make every
# past preview branch deletable on the first run.
if [ -z "${max_age//0/}" ]; then
  echo "MAX_AGE_DAYS must be a positive integer, got '$max_age'." >&2
  exit 2
fi

case "$dry_run" in
  0 | 1) ;;
  *)
    echo "DRY_RUN must be 0 or 1, got '$dry_run'." >&2
    exit 2
    ;;
esac

# The API key goes through a config fd, not argv: the process list is readable by every
# user on the runner, and this repository keeps credentials out of command lines.
neon_curl_config() {
  printf 'header = "Authorization: Bearer %s"\n' "$NEON_API_KEY"
}

case "$confirm_delete" in
  0 | 1) ;;
  *)
    echo "CONFIRM_DELETE must be 0 or 1, got '$confirm_delete'." >&2
    exit 2
    ;;
esac
if [ -z "$github_token" ] || [ -z "$github_repository" ]; then
  echo "GH_TOKEN and GITHUB_REPOSITORY are required to protect open pull requests." >&2
  exit 2
fi
case "$github_repository" in
  */*) ;;
  *)
    echo "GITHUB_REPOSITORY must be owner/repository." >&2
    exit 2
    ;;
esac

pages=$(mktemp)
records=$(mktemp)
open_prs=$(mktemp)
active_branches=$(mktemp)
trap 'rm -f "$pages" "$records" "$open_prs" "$active_branches"' EXIT

# Appends every branch-list page to $pages as one JSON document per line. Neon's list is
# cursor-paginated: pagination.next is opaque and passed back as `cursor`, and it is absent
# on the last page. Sorted updated_at-descending by default, so old branches can sit on a
# later page behind a backlog of recent ones.
collect_branches() {
  local guard=0 args body cursor next
  cursor=""
  while :; do
    args=(--silent --show-error --fail-with-body --max-time 20
      --header "Accept: application/json"
      -G "${api}/projects/${project}/branches"
      --data-urlencode "limit=100")
    if [ -n "$cursor" ]; then
      args+=(--data-urlencode "cursor=$cursor")
    fi
    body=$(curl "${args[@]}" --config <(neon_curl_config)) || {
      echo "::error::Neon's branch list request failed; refusing to sweep." >&2
      return 1
    }
    printf '%s\n' "$body" >>"$pages"
    next=$(printf '%s' "$body" | python3 -c '
import json
import sys

try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(2)
if not isinstance(data, dict):
    sys.exit(2)
# Neon omits `pagination` on the final page, so only validate the shape when the key is
# present. A present-but-wrong shape is still a parse failure: guessing that it means
# "terminal" could skip unread pages and delete branches from an incomplete listing.
if "pagination" in data:
    pagination = data["pagination"]
    if not isinstance(pagination, dict):
        sys.exit(2)
    next_cursor = pagination.get("next")
    if next_cursor is not None and not isinstance(next_cursor, str):
        sys.exit(2)
else:
    next_cursor = None
print(next_cursor or "")
') || {
      echo "::error::Neon returned a branch list that could not be parsed; refusing to sweep." >&2
      return 1
    }
    if [ -z "$next" ]; then
      return 0
    fi
    cursor="$next"

    # A well-behaved cursor ends at the last page; this guard only convicts a server that
    # keeps answering with the same or a fresh cursor forever.
    guard=$((guard + 1))
    if [ "$guard" -gt 100 ]; then
      echo "::error::Neon's branch list pagination did not end within 100 pages." >&2
      return 1
    fi
  done
}

# Reads every page from stdin and prints one record per line:
#   TOTAL<TAB><n>                     branches seen across all pages
#   REFUSE<TAB><name>                 a default branch matching preview/*
#   DELETE<TAB><id><TAB><name><TAB><updated_at>
# Exit code 2 means a page, branch or timestamp did not have the documented shape; the
# caller aborts, and nothing has been deleted yet.
classify() {
  python3 -c '
import datetime
import json
import sys

max_age = int(sys.argv[1])
now = datetime.datetime.now(datetime.timezone.utc)
deletes = []
refusals = []
total = 0

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    try:
        page = json.loads(line)
    except Exception:
        sys.exit(2)
    if not isinstance(page, dict):
        sys.exit(2)
    branches = page.get("branches")
    if not isinstance(branches, list):
        sys.exit(2)
    for item in branches:
        if not isinstance(item, dict):
            sys.exit(2)
        name = item.get("name")
        branch_id = item.get("id")
        if not isinstance(name, str) or not isinstance(branch_id, str):
            sys.exit(2)
        total += 1
        default = item.get("default")
        if not isinstance(default, bool):
            print("branch %s has no boolean default flag" % name, file=sys.stderr)
            sys.exit(2)
        if default:
            if name.startswith("preview/"):
                refusals.append(name)
            continue
        if not name.startswith("preview/"):
            continue
        updated_at = item.get("updated_at")
        if not isinstance(updated_at, str) or not updated_at:
            print("branch %s has no usable updated_at" % name, file=sys.stderr)
            sys.exit(2)
        try:
            moment = datetime.datetime.fromisoformat(updated_at.replace("Z", "+00:00"))
        except ValueError:
            print("branch %s has an unparseable updated_at: %s" % (name, updated_at), file=sys.stderr)
            sys.exit(2)
        if moment.tzinfo is None:
            # A naive timestamp has no unambiguous age; guessing one way could delete a
            # live branch or leave the cap full forever.
            print("branch %s has a timezone-less updated_at: %s" % (name, updated_at), file=sys.stderr)
            sys.exit(2)
        if now - moment > datetime.timedelta(days=max_age):
            deletes.append((branch_id, name, updated_at))

for name in refusals:
    print("REFUSE\t%s" % name)
print("TOTAL\t%d" % total)
for branch_id, name, updated_at in deletes:
    print("DELETE\t%s\t%s\t%s" % (branch_id, name, updated_at))
' "$max_age"
}

delete_branch() {
  local id="$1" name="$2" status
  # The status code is read instead of relying on --fail so that a 404 between the list
  # call and this one is not a failure: the branch is already gone, which is the end state
  # this script exists to reach. Any other non-2xx is loud.
  status=$(curl --silent --show-error --max-time 20 --retry 2 \
    --request DELETE \
    --output /dev/null \
    --write-out '%{http_code}' \
    --config <(neon_curl_config) \
    "${api}/projects/${project}/branches/${id}") || status="000"
  case "$status" in
    2??) echo "Deleted Neon branch '$name' (id $id)." ;;
    404) echo "Neon branch '$name' was already gone; counting it as deleted." ;;
    *)
      echo "::error::Deleting Neon branch '$name' failed with HTTP ${status}." >&2
      return 1
      ;;
  esac
}

# Revalidate a candidate immediately before deletion: a PR opened or reopened after the
# initial inventory must shield its preview branch. Fail closed: if the API call fails,
# treat the branch as in use rather than risk deleting a live preview branch.
# gh pr list does not accept --arg, so fetch the JSON and parse the owner match here.
branch_has_open_pr() {
  local branch="$1" out
  out=$(gh pr list --repo "$github_repository" --head "$branch" --state open \
    --json headRefName,headRepositoryOwner 2>/dev/null) || return 0
  # If any returned open PR belongs to this repo, the branch is in use.
  printf '%s' "$out" | python3 -c '
import json
import sys

try:
    payload = json.load(sys.stdin)
except (json.JSONDecodeError, OSError):
    sys.exit(1)
if not isinstance(payload, list):
    sys.exit(1)
repo_owner = sys.argv[1]
for pull_request in payload:
    if not isinstance(pull_request, dict):
        continue
    head_repo = pull_request.get("headRepositoryOwner") or {}
    if isinstance(head_repo, dict) and head_repo.get("login") == repo_owner:
        sys.exit(0)
sys.exit(1)
' "$github_repository_owner"
}

collect_branches
if ! classify <"$pages" >"$records"; then
  echo "::error::Neon's branch list could not be classified; refusing to sweep." >&2
  exit 1
fi

mapfile -t record_list <"$records"

# Validate the whole listing before the first DELETE. A default branch that matches the
# preview pattern means the API and this script disagree about what production is, and
# nothing in that listing can be trusted.
for record in "${record_list[@]}"; do
  if [ "${record%%$'\t'*}" = "REFUSE" ]; then
    echo "::error::Neon lists '${record#*$'\t'}' as the default branch but it matches preview/*; refusing to sweep." >&2
    exit 1
  fi
done

# A missing or malformed PR inventory must not turn an active branch into a deletion
# candidate. gh uses GH_TOKEN from the environment; the token is never passed in argv.
# Fork PRs are excluded: a same-named head branch in a fork must not shield this repo's
# preview/X branch from deletion.
if ! gh pr list --repo "$github_repository" --state open --limit 1000 \
  --json headRefName,headRepositoryOwner >"$open_prs"; then
  echo "::error::Could not retrieve open pull requests; refusing to sweep." >&2
  exit 1
fi
if ! python3 -c '
import json
import sys

try:
    payload = json.load(sys.stdin)
except (json.JSONDecodeError, OSError):
    sys.exit(1)
if not isinstance(payload, list) or len(payload) >= 1000:
    sys.exit(1)
repo_owner = sys.argv[1]
for pull_request in payload:
    if not isinstance(pull_request, dict):
        sys.exit(1)
    head_repo = pull_request.get("headRepositoryOwner") or {}
    if not isinstance(head_repo, dict) or head_repo.get("login") != repo_owner:
        continue
    name = pull_request.get("headRefName")
    if not isinstance(name, str) or not name or "\t" in name or "\n" in name:
        sys.exit(1)
    print(name)
' "$github_repository_owner" <"$open_prs" >"$active_branches"; then
  echo "::error::Open pull-request inventory was malformed or truncated; refusing to sweep." >&2
  exit 1
fi
declare -A open_pr_branches=()
while IFS= read -r branch_name; do
  open_pr_branches["$branch_name"]=1
done <"$active_branches"

total=0
deleted=0
eligible=0
for record in "${record_list[@]}"; do
  kind="${record%%$'\t'*}"
  if [ "$kind" != "DELETE" ]; then
    continue
  fi
  rest="${record#*$'\t'}"
  rest="${rest#*$'\t'}"
  name="${rest%%$'\t'*}"
  pull_request_branch="${name#preview/}"
  if [ -n "${open_pr_branches[$pull_request_branch]+present}" ]; then
    echo "Keeping '$name': an open pull request still uses this branch."
  else
    eligible=$((eligible + 1))
  fi
done
if [ "$dry_run" = "0" ] && [ "$eligible" -gt 0 ] && [ "$confirm_delete" != "1" ]; then
  echo "::error::CONFIRM_DELETE=1 is required before deleting stale preview branches." >&2
  exit 2
fi

for record in "${record_list[@]}"; do
  kind="${record%%$'\t'*}"
  rest="${record#*$'\t'}"
  case "$kind" in
    TOTAL) total="$rest" ;;
    DELETE)
      id="${rest%%$'\t'*}"
      rest="${rest#*$'\t'}"
      name="${rest%%$'\t'*}"
      updated_at="${rest#*$'\t'}"
      pull_request_branch="${name#preview/}"
      if [ -n "${open_pr_branches[$pull_request_branch]+present}" ] || branch_has_open_pr "$pull_request_branch"; then
        echo "Keeping '$name': an open pull request still uses this branch."
        continue
      fi
      if [ "$dry_run" != "0" ]; then
        echo "Would delete '$name' (id $id, updated $updated_at)."
        continue
      fi
      delete_branch "$id" "$name"
      deleted=$((deleted + 1))
      ;;
  esac
done

echo "deleted=${deleted} kept=$((total - deleted))"
