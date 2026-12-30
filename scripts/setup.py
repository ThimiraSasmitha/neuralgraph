#!/usr/bin/env python3
"""Validate contract artifacts and optionally run migrations, seeding, and tests.

All output is logged to logs/setup.log (child scripts log to their own files in logs/).
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

import requests

from common import (
    DATA_DIR,
    DEFAULT_BASE_URL,
    LOGS_DIR,
    MIGRATIONS_DIR,
    SCRIPTS_DIR,
    TESTS_DIR,
    configure_logging,
    get_base_url,
    get_database_url,
    iter_migrations,
    load_json,
)

log = configure_logging("setup.log", "neuralgraph.setup")

REQUIRED_COLUMNS = {
    "nodes": ["id UUID", "label TEXT", "metadata JSONB", "created_at TIMESTAMPTZ"],
    "edges": ["id UUID", "source_id UUID", "target_id UUID", "weight"],
}


def validate_migrations() -> bool:
    migrations = list(iter_migrations())
    if not migrations:
        log.error("no forward migrations found in %s", MIGRATIONS_DIR)
        return False
    combined = "\n".join(p.read_text(encoding="utf-8") for p in migrations)
    ok = True
    for table, columns in REQUIRED_COLUMNS.items():
        if f"CREATE TABLE IF NOT EXISTS {table}" not in combined and f"CREATE TABLE {table}" not in combined:
            log.error("migrations do not define table %s", table)
            ok = False
            continue
        for column in columns:
            if column not in combined:
                log.error("migrations do not define %s.%s", table, column)
                ok = False
    if ok:
        log.info("migrations OK: %d file(s), tables nodes and edges match the contract", len(migrations))
    return ok


def validate_data() -> bool:
    nodes = load_json(DATA_DIR / "seed_nodes.json")
    edges = load_json(DATA_DIR / "seed_edges.json")
    graph = load_json(DATA_DIR / "sample_graph.json")
    labels = {n["label"] for n in nodes}
    ok = True
    for node in nodes:
        if not isinstance(node.get("label"), str) or not isinstance(node.get("metadata"), dict):
            log.error("invalid seed node: %s", node)
            ok = False
    for edge in edges:
        if edge["source_label"] not in labels or edge["target_label"] not in labels:
            log.error("seed edge references unknown label: %s", edge)
            ok = False
        if not isinstance(edge["weight"], (int, float)):
            log.error("seed edge weight must be numeric: %s", edge)
            ok = False
    if not isinstance(graph.get("nodes"), list) or not isinstance(graph.get("edges"), list):
        log.error("sample_graph.json must contain 'nodes' and 'edges' arrays")
        ok = False
    if ok:
        log.info("data OK: %d seed node(s), %d seed edge(s), sample graph valid", len(nodes), len(edges))
    return ok


def check_api(base_url: str) -> None:
    try:
        response = requests.get(f"{base_url.rstrip('/')}/api/graph", timeout=3)
        log.info("API %s reachable: HTTP %d", base_url, response.status_code)
    except requests.RequestException as exc:
        log.info("API %s not reachable right now (%s)", base_url, exc)


def run_child(script: str, *extra: str) -> int:
    result = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / script), *extra],
        check=False,
    )
    return result.returncode


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check contract artifacts and run setup steps")
    parser.add_argument("--migrate", action="store_true", help="apply pending SQL migrations")
    parser.add_argument("--seed", action="store_true", help="seed the API with data/seed_*.json")
    parser.add_argument("--test", action="store_true", help="run the pytest suite")
    parser.add_argument("--dry-run", action="store_true", help="no database or API writes")
    parser.add_argument("--database-url", default=get_database_url())
    parser.add_argument("--base-url", default=get_base_url())
    args = parser.parse_args(argv)

    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    log.info("project root: %s", Path(__file__).resolve().parent.parent)
    log.info("log directory: %s", LOGS_DIR)
    log.info("API base URL: %s (default %s)", args.base_url, DEFAULT_BASE_URL)

    if not (validate_migrations() and validate_data()):
        return 1
    check_api(args.base_url)

    rc = 0
    if args.migrate:
        rc |= run_child("migrate.py", "--database-url", args.database_url, *(["--dry-run"] if args.dry_run else []))
    if args.seed:
        rc |= run_child("seed.py", "--base-url", args.base_url, *(["--dry-run"] if args.dry_run else []))
    if args.test:
        env = os.environ.copy()
        env["API_BASE_URL"] = args.base_url
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                str(TESTS_DIR),
                "-q",
                f"--log-file={LOGS_DIR / 'tests.log'}",
            ],
            cwd=str(Path(__file__).resolve().parent.parent),
            env=env,
            check=False,
        )
        rc |= result.returncode
    return rc


if __name__ == "__main__":
    sys.exit(main())
