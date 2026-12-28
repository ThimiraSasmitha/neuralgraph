# Testing Guide

This guide outlines verification practices for NeuralGraph across Rust crates, the shared API contract, configuration files, and the frontend.

## Rust Checks

Run formatting, linting, and tests across the workspace (matching `.github/workflows/ci.yml`):

```sh
cargo fmt --all -- --check
cargo clippy --workspace --all-targets
cargo test --workspace
```

Run tests for a single crate while iterating:

```sh
cargo test -p neuralgraph-graph
```

## Shared API Contract Smoke Tests

With PostgreSQL and the API server running on `http://localhost:8080`:

```sh
# 1. Create two nodes
curl -sS -X POST http://localhost:8080/api/nodes \
  -H "Content-Type: application/json" \
  -d '{"label": "Rust", "metadata": {"kind": "language"}}'

curl -sS -X POST http://localhost:8080/api/nodes \
  -H "Content-Type: application/json" \
  -d '{"label": "Knowledge Graph", "metadata": {"kind": "concept"}}'

# 2. Link the nodes (replace UUIDs with the returned `id` values)
curl -sS -X POST http://localhost:8080/api/edges \
  -H "Content-Type: application/json" \
  -d '{"source_id": "<SOURCE_UUID>", "target_id": "<TARGET_UUID>", "weight": 0.5}'

# 3. Verify the full graph response contains both nodes and the edge
curl -sS http://localhost:8080/api/graph
```

Expected response shapes:

- `POST /api/nodes`: `{ "id": "uuid", "label": "string", "created_at": "iso-timestamp" }`
- `POST /api/edges`: `{ "id": "uuid", "status": "ok" }`
- `GET /api/graph`: `{ "nodes": [...], "edges": [...] }`

## Database Schema Verification

Confirm PostgreSQL matches the shared contract tables:

```sh
docker compose exec postgres psql -U neuralgraph -d neuralgraph -c "\d nodes" -c "\d edges"
```

Expected columns:

- `nodes`: `id UUID PK`, `label TEXT`, `metadata JSONB`, `created_at TIMESTAMPTZ`
- `edges`: `id UUID PK`, `source_id UUID`, `target_id UUID`, `weight FLOAT`

## Configuration & Spec Validation

Validate TOML configuration files and YAML files locally with Python 3.12+:

```sh
python3 -c "import pathlib, tomllib; [tomllib.load(p.open('rb')) for p in pathlib.Path('config').glob('*.toml')]; print('TOML OK')"
python3 -c "import yaml; yaml.safe_load(open('docs/api/openapi.yaml')); yaml.safe_load(open('docker-compose.yml')); print('YAML OK')"
```

## Frontend Checks

```sh
cd frontend
npx tsc --noEmit
npm run build
```

## Test Fixtures

Place small, deterministic test fixtures under `tests/fixtures/`. Keep large datasets out of Git (see `.gitignore` rules for `data/`).
