# Architecture Overview

NeuralGraph is structured as a modular Rust workspace paired with a React + TypeScript + Vite frontend, PostgreSQL for relational graph persistence, and Qdrant for vector similarity search.

## System Architecture

```mermaid
flowchart TB
    Frontend["Frontend (React + Vite)"] -->|"HTTP JSON (http://localhost:8080)"| API["neuralgraph-api (Axum)"]
    CLI["neuralgraph-cli"] --> Ingestion["neuralgraph-ingestion"]
    CLI --> Retrieval["neuralgraph-retrieval"]

    API --> Core["neuralgraph-core"]
    API --> Graph["neuralgraph-graph"]
    API --> Storage["neuralgraph-storage"]
    API --> Ingestion
    API --> Retrieval
    API --> Reasoning["neuralgraph-reasoning"]

    Ingestion --> Embeddings["neuralgraph-embeddings"]
    Ingestion --> Graph
    Retrieval --> Embeddings
    Retrieval --> Graph
    Retrieval --> Storage
    Reasoning --> Retrieval

    Storage --> Postgres[("PostgreSQL\n(nodes, edges)")]
    Storage --> Qdrant[("Qdrant\n(Vector Chunks)")]
```

## Workspace Crates

| Crate | Responsibility | Key Modules |
| --- | --- | --- |
| `neuralgraph-core` | Shared domain types, configuration loading, error types, traits, and helpers. | `config`, `error`, `models`, `traits`, `types`, `utils` |
| `neuralgraph-storage` | Persistence layer for PostgreSQL (`nodes`, `edges`), Qdrant collections, repositories, and migrations. | `postgres`, `qdrant`, `repositories`, `migrations` |
| `neuralgraph-graph` | In-memory graph construction, entity/relationship management, traversal, and graph algorithms. | `algorithms`, `builder`, `entities`, `relationships`, `traversal` |
| `neuralgraph-embeddings` | Embedding provider abstraction, model loading, batching, and vectorization. | `batching`, `models`, `provider`, `vectorization` |
| `neuralgraph-ingestion` | Document loading, parsing, chunking, metadata extraction, and ingestion orchestration. | `loaders`, `parsers`, `chunking`, `metadata`, `pipeline` |
| `neuralgraph-retrieval` | Vector search, graph neighborhood expansion, hybrid fusion, reranking, and context assembly. | `vector`, `graph`, `hybrid`, `reranking`, `context` |
| `neuralgraph-reasoning` | Prompt templates, claim extraction, contradiction checks, citations, and grounded answering. | `answering`, `citations`, `claims`, `contradictions`, `prompts` |
| `neuralgraph-api` | HTTP API server built on Axum exposing the shared contract on `http://localhost:8080`. | `dto`, `handlers`, `middleware`, `routes`, `state` |
| `neuralgraph-cli` | Command-line interface for ingestion, graph inspection, and query workflows. | `commands`, `output` |

## Shared API Contract

The backend serves JSON over HTTP at `http://localhost:8080`:

- `POST /api/nodes` — accepts `{ "label": "string", "metadata": {} }`, returns `{ "id": "uuid", "label": "string", "created_at": "iso-timestamp" }`.
- `GET /api/graph` — returns `{ "nodes": [...], "edges": [...] }`.
- `POST /api/edges` — accepts `{ "source_id": "uuid", "target_id": "uuid", "weight": 0.5 }`, returns `{ "id": "uuid", "status": "ok" }`.

See [`docs/api/openapi.yaml`](../api/openapi.yaml) for the formal OpenAPI 3.1.0 specification.

## Persistence Schema

PostgreSQL holds the canonical graph tables:

```sql
CREATE TABLE nodes (
    id UUID PRIMARY KEY,
    label TEXT,
    metadata JSONB,
    created_at TIMESTAMPTZ
);

CREATE TABLE edges (
    id UUID PRIMARY KEY,
    source_id UUID,
    target_id UUID,
    weight FLOAT
);
```

Qdrant stores dense vector embeddings for document chunks and node descriptions to support hybrid retrieval alongside graph traversal.

## Configuration Layering

Application configuration uses layered TOML files in `config/` overridden by environment variables (documented in `.env.example`):

1. `config/default.toml` — baseline settings for all environments.
2. `config/development.toml` or `config/production.toml` — environment profile selected via `APP_ENV`.
3. Process environment variables (`DATABASE_URL`, `QDRANT_URL`, `SERVER_PORT`, etc.).
