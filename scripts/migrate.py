#!/usr/bin/env python3
"""Apply or roll back SQL migrations from `migrations/` using psql.

Usage:
    python scripts/migrate.py --status
    python scripts/migrate.py --dry-run
    python scripts/migrate.py                  # apply pending forward migrations
    python scripts/migrate.py --rollback        # roll back the most recent migration
    python scripts/migrate.py --rollback-all

All output is logged to logs/migrations.log.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys

from common import configure_logging, get_database_url, iter_migrations, iter_rollbacks

log = configure_logging("migrations.log", "neuralgraph.migrations")

HISTORY_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS schema_migrations (
    version TEXT PRIMARY KEY,
    applied_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
"""


def run_psql(database_url: str, sql: str | None = None, script: str | None = None) -> str:
    cmd = [shutil.which("psql") or "psql", database_url, "-v", "ON_ERROR_STOP=1"]
    if script is not None:
        cmd += ["-f", script]
    if sql is not None:
        cmd += ["-c", sql]
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(f"psql failed (exit {result.returncode}): {result.stderr.strip()}")
    return result.stdout.strip()


def applied_versions(database_url: str) -> list[str]:
    run_psql(database_url, sql=HISTORY_TABLE_SQL)
    out = run_psql(database_url, sql="SELECT version FROM schema_migrations ORDER BY version;")
    return [line.strip() for line in out.splitlines() if line.strip()]


def apply_migrations(database_url: str, dry_run: bool = False) -> int:
    applied = set(applied_versions(database_url)) if not dry_run else set()
    count = 0
    for migration in iter_migrations():
        version = migration.name
        if version in applied:
            log.info("skip   %s (already applied)", version)
            continue
        if dry_run:
            log.info("would apply %s", version)
        else:
            log.info("apply  %s", version)
            run_psql(database_url, script=str(migration))
            run_psql(
                database_url,
                sql="INSERT INTO schema_migrations (version) VALUES ('%s') ON CONFLICT DO NOTHING;" % version,
            )
        count += 1
    return count


def rollback(database_url: str, all_steps: bool = False, dry_run: bool = False) -> int:
    applied = set(applied_versions(database_url)) if not dry_run else {p.name for p in iter_migrations()}
    rollbacks = {p.name.replace(".down.sql", ".sql"): p for p in iter_rollbacks()}
    count = 0
    for version, script in rollbacks.items():
        if version not in applied:
            continue
        if dry_run:
            log.info("would roll back %s", version)
        else:
            log.info("rollback %s", version)
            run_psql(database_url, script=str(script))
            run_psql(database_url, sql="DELETE FROM schema_migrations WHERE version = '%s';" % version)
        count += 1
        if not all_steps:
            break
    return count


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Manage PostgreSQL graph schema migrations")
    parser.add_argument("--database-url", default=get_database_url())
    parser.add_argument("--status", action="store_true", help="show applied and pending migrations")
    parser.add_argument("--rollback", action="store_true", help="roll back the latest applied migration")
    parser.add_argument("--rollback-all", action="store_true", help="roll back all applied migrations")
    parser.add_argument("--dry-run", action="store_true", help="print actions without touching the database")
    args = parser.parse_args(argv)

    migrations = [p.name for p in iter_migrations()]
    try:
        applied = set(applied_versions(args.database_url))
    except (FileNotFoundError, RuntimeError) as exc:
        if args.dry_run:
            log.warning("psql unavailable (%s); continuing in dry-run mode", exc)
            applied = set()
        else:
            log.error("%s", exc)
            return 2

    if args.status:
        for name in migrations:
            state = "applied" if name in applied else "pending"
            log.info("%-8s %s", state, name)
        return 0

    try:
        if args.rollback or args.rollback_all:
            count = rollback(args.database_url, all_steps=args.rollback_all, dry_run=args.dry_run)
            log.info("rollback complete: %d migration(s)", count)
        else:
            count = apply_migrations(args.database_url, dry_run=args.dry_run)
            log.info("migrations complete: %d applied", count)
    except RuntimeError as exc:
        log.error("%s", exc)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
