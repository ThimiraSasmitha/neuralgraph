#!/usr/bin/env python3
"""Seed the API defined by the shared contract using `data/seed_*.json`.

Creates nodes via POST /api/nodes, resolves their returned UUIDs by label,
and creates edges via POST /api/edges. Logs to logs/seed.log.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

import requests

from common import DATA_DIR, configure_logging, get_base_url, load_json

log = configure_logging("seed.log", "neuralgraph.seed")


def post_json(session: requests.Session, url: str, payload: dict[str, Any]) -> dict[str, Any]:
    response = session.post(url, json=payload, timeout=10)
    if not response.ok:
        raise RuntimeError(f"POST {url} returned {response.status_code}: {response.text}")
    return response.json()


def seed(base_url: str, nodes_file: Path, edges_file: Path, dry_run: bool = False) -> tuple[int, int]:
    nodes: list[dict[str, Any]] = load_json(nodes_file)
    edges: list[dict[str, Any]] = load_json(edges_file)
    base_url = base_url.rstrip("/")

    if dry_run:
        log.info("dry-run: %d nodes, %d edges from %s and %s", len(nodes), len(edges), nodes_file.name, edges_file.name)
        return len(nodes), len(edges)

    with requests.Session() as session:
        response = session.get(f"{base_url}/api/graph", timeout=10)
        if not response.ok:
            raise RuntimeError(f"GET {base_url}/api/graph returned {response.status_code}")

        label_to_id: dict[str, str] = {}
        for node in nodes:
            body = {"label": node["label"], "metadata": node.get("metadata", {})}
            created = post_json(session, f"{base_url}/api/nodes", body)
            label_to_id[node["label"]] = created["id"]
            log.info("created node %s -> %s", node["label"], created["id"])

        edge_count = 0
        for edge in edges:
            source_id = label_to_id.get(edge["source_label"])
            target_id = label_to_id.get(edge["target_label"])
            if source_id is None or target_id is None:
                raise ValueError(f"Unknown label in {edges_file.name}: {edge}")
            body = {"source_id": source_id, "target_id": target_id, "weight": float(edge["weight"])}
            created = post_json(session, f"{base_url}/api/edges", body)
            if created.get("status") != "ok":
                raise RuntimeError(f"Unexpected edge response: {created}")
            edge_count += 1
            log.info("created edge %s -> %s (%s)", edge["source_label"], edge["target_label"], created["id"])

    return len(label_to_id), edge_count


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Seed nodes and edges through the HTTP API")
    parser.add_argument("--base-url", default=get_base_url())
    parser.add_argument("--nodes", type=Path, default=DATA_DIR / "seed_nodes.json")
    parser.add_argument("--edges", type=Path, default=DATA_DIR / "seed_edges.json")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    try:
        node_count, edge_count = seed(args.base_url, args.nodes, args.edges, dry_run=args.dry_run)
    except (OSError, ValueError, KeyError, RuntimeError, requests.RequestException) as exc:
        log.error("seed failed: %s", exc)
        return 1
    log.info("seeded %d node(s) and %d edge(s)", node_count, edge_count)
    return 0


if __name__ == "__main__":
    sys.exit(main())
