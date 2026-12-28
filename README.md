# NeuralGraph

NeuralGraph is an AI-powered knowledge management system built with Rust that transforms unstructured documents into an interconnected, evolving knowledge graph. It combines graph-based reasoning with vector search to enable context-aware retrieval, source-grounded question answering, and intelligent knowledge discovery across documents.

> **Status:** Currently under active development. The repository contains the multi-crate workspace layout, configuration, Docker setup, and documentation; the full API and pipeline implementations are in progress.

## Shared API Contract

- **Backend Base URL:** `http://localhost:8080`
- **OpenAPI Specification:** [`docs/api/openapi.yaml`](docs/api/openapi.yaml)

| Method | Endpoint | Request Body | Response Body |
| --- | --- | --- | --- |
| `POST` | `/api/nodes` | `{ "label": "string", "metadata": {} }` | `{ "id": "uuid", "label": "string", "created_at": "iso-timestamp" }` |
| `GET` | `/api/graph` | — | `{ "nodes": [...], "edges": [...] }` |
| `POST` | `/api/edges` | `{ "source_id": "uuid", "target_id": "uuid", "weight": 0.5 }` | `{ "id": "uuid", "status": "ok" }` |

> **Note:** The current starter binary in `crates/neuralgraph-api/src/main.rs` binds `127.0.0.1:3000` and exposes only `GET /health` until the full API server contract on `http://localhost:8080` is wired up.

### Database Schema

PostgreSQL stores the core graph entities in two shared-contract tables:

| Table | Columns |
| --- | --- |
| `nodes` | `id UUID PK`, `label TEXT`, `metadata JSONB`, `created_at TIMESTAMPTZ` |
| `edges` | `id UUID PK`, `source_id UUID`, `target_id UUID`, `weight FLOAT` |

## Repository Layout

```text
.
├── config/                 # Layered TOML configuration (default, development, production)
├── crates/                 # Rust workspace crates
│   ├── neuralgraph-api/        # HTTP API server (Axum)
│   ├── neuralgraph-cli/        # Command-line interface
│   ├── neuralgraph-core/       # Shared types, errors, config, traits
│   ├── neuralgraph-embeddings/ # Embedding providers and batch vectorization
│   ├── neuralgraph-graph/      # Graph builder, traversal, algorithms
│   ├── neuralgraph-ingestion/  # Loaders, parsers, chunking, metadata pipeline
│   ├── neuralgraph-reasoning/  # Grounded answering, claims, citations, contradictions
│   ├── neuralgraph-retrieval/  # Vector, graph, hybrid retrieval and reranking
│   └── neuralgraph-storage/    # PostgreSQL, Qdrant, repositories, migrations
├── docs/                   # Architecture, API spec, dev guides, research, roadmap
├── frontend/               # React + TypeScript + Vite web application
├── migrations/             # Database schema migrations
├── data/                   # Local data directory (large files gitignored)
├── models/                 # Local embedding/LLM model weights (gitignored)
├── logs/                   # Runtime logs (gitignored)
├── tests/                  # Integration test fixtures
├── scripts/                # Local dev and verification scripts
├── Dockerfile              # Multi-stage container build for neuralgraph-api
├── docker-compose.yml      # PostgreSQL, Qdrant, API, and frontend services
└── .env.example            # Environment variable template
```

## Quick Start

### 1. Configure Environment

```sh
cp .env.example .env
```

Layered configuration lives in [`config/`](config/):

1. `config/default.toml` — base defaults (port `8080`, PostgreSQL, Qdrant, graph/retrieval/reasoning settings)
2. `config/development.toml` or `config/production.toml` — selected via `APP_ENV`
3. Environment variables from `.env` or runtime environment override file values

### 2. Start Infrastructure (PostgreSQL & Qdrant)

```sh
docker compose up -d postgres qdrant
```

To run the full containerized stack (once workspace manifests and frontend packages are populated):

```sh
docker compose --profile full up --build
```

### 3. Run Locally

See [`docs/development/setup.md`](docs/development/setup.md) for detailed Rust and frontend prerequisites and local commands.

```sh
# Backend API
cargo run --bin neuralgraph-api

# Frontend (in frontend/)
npm install
npm run dev
```

### 4. Example API Calls

```sh
# Create a node
curl -X POST http://localhost:8080/api/nodes \
  -H "Content-Type: application/json" \
  -d '{"label": "GraphRAG", "metadata": {"type": "concept"}}'

# Create an edge between two nodes
curl -X POST http://localhost:8080/api/edges \
  -H "Content-Type: application/json" \
  -d '{"source_id": "<SOURCE_UUID>", "target_id": "<TARGET_UUID>", "weight": 0.5}'

# Fetch the full graph
curl http://localhost:8080/api/graph
```

## Documentation

- **API Contract:** [`docs/api/openapi.yaml`](docs/api/openapi.yaml)
- **Architecture Overview:** [`docs/architecture/overview.md`](docs/architecture/overview.md)
- **Data Flow:** [`docs/architecture/data-flow.md`](docs/architecture/data-flow.md)
- **Architecture Decision Records (ADRs):** [`docs/architecture/decisions/`](docs/architecture/decisions/README.md)
- **Development Setup:** [`docs/development/setup.md`](docs/development/setup.md)
- **Testing Guide:** [`docs/development/testing.md`](docs/development/testing.md)
- **Research Notes:**
  - [`docs/research/entity-extraction.md`](docs/research/entity-extraction.md)
  - [`docs/research/graph-rag.md`](docs/research/graph-rag.md)
- **Roadmap:** [`docs/roadmap/README.md`](docs/roadmap/README.md)

## Contributing

1. Review the [Pull Request Template](.github/PULL_REQUEST_TEMPLATE.md) before opening a PR.
2. Keep changes aligned with the shared API contract and PostgreSQL schema.
3. Do not commit secrets, `.env` files, `logs/`, model weights, or large files under `data/`.

## License

This project is licensed under the MIT License. See [`LICENSE`](LICENSE) for details.
