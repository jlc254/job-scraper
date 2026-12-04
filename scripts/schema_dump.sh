#!/usr/bin/env bash
# Dump the migrated schema in a form that is stable enough to diff in CI.
#
# What: `pg_dump --schema-only` run inside the postgres:18 image, with the parts that
# change on every run stripped out, printed on stdout.
# Inputs: the direct (non-pooled) connection string as $1, e.g. $TEST_DATABASE_URL.
# Outputs: normalized SQL on stdout, suitable for `diff -u docs/database/schema.sql -`.
# Failure behavior: exit 2 for a pooled DSN or missing argument; otherwise the pg_dump
# exit status. The connection string is passed by environment, never on the command line.
#
# The dump runs inside the image because the runner's own pg_dump (16 on ubuntu-24.04)
# refuses a Postgres 18 server. `--network host` lets the container reach a database
# listening on the runner's own localhost.
set -euo pipefail

if [ "$#" -lt 1 ] || [ -z "${1:-}" ]; then
  echo "usage: schema_dump.sh <direct-dsn>" >&2
  exit 2
fi
DSN="$1"

# Classify the host only. A direct URL may legitimately contain `-pooler.` in its
# password, database name, or query string, and must not be refused for that.
authority="${DSN#*://}"
authority="${authority%%/*}"
hostport="${authority##*@}"
hostport="${hostport%%\?*}"
hostport="${hostport%%#*}"
case "$hostport" in
  \[*\]*) host="${hostport#[}"; host="${host%%]*}" ;;
  *) host="${hostport%%:*}" ;;
esac
case "$host" in
  *-pooler.*) echo "refusing pooled DSN; use the direct (non-pooled) host" >&2; exit 2 ;;
esac

PGURL="$DSN" docker run --rm --network host -e PGURL postgres:18 \
  sh -c 'pg_dump "$PGURL" --schema-only --no-owner --no-privileges' \
| awk '
    # Keep only the object definitions. The prologue (header comments, the \restrict
    # token, and the session SETs) changes on every run; the trailer is the completion
    # notice. Both live outside the first `-- Name:` marker. Inside the body every line
    # is SQL, including lines that begin with `--` or `SET` because they belong to a
    # literal or a function body, so they must not be filtered.
    { line[NR] = $0 }
    END {
      start = 0
      stop = NR
      for (i = 1; i <= NR; i++) {
        if (start == 0 && line[i] ~ /^-- Name: /) start = i
        if (line[i] == "-- PostgreSQL database dump complete") { stop = i - 1; break }
      }
      if (start == 0) exit
      # Drop the separator (a blank line plus `--`) that precedes the trailer.
      while (stop > start && (line[stop] ~ /^[[:space:]]*$/ || line[stop] == "--")) stop--
      for (i = start; i <= stop; i++) print line[i]
    }
  '
