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

DSN="${1:?usage: schema_dump.sh <direct-dsn>}"
case "$DSN" in
  *-pooler.*) echo "refusing pooled DSN; use the direct (non-pooled) host" >&2; exit 2 ;;
esac

PGURL="$DSN" docker run --rm --network host -e PGURL postgres:18 \
  sh -c 'pg_dump "$PGURL" --schema-only --no-owner --no-privileges' \
| awk '
    # Header comment embeds the server version and dump timestamp.
    /^--/ { next }
    # Session settings embed the database name and role.
    /^SET / { next }
    /^SELECT pg_catalog\.set_config/ { next }
    # PG 18 wraps the dump in a random per-run token (CVE-2025-1094 hardening).
    /^\\restrict/ { next }
    /^\\unrestrict/ { next }
    /^$/ { next }
    { print }
  '
