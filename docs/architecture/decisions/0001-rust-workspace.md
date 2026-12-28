# ADR 0001: Use a Multi-Crate Rust Workspace

## Status

Accepted

## Context

NeuralGraph combines several distinct concerns: HTTP API serving, CLI tooling, document ingestion, embedding generation, graph algorithms, hybrid retrieval, reasoning with citations, and persistence across PostgreSQL and Qdrant. Putting all of this into a single crate would blur module boundaries, slow incremental compilation, and make it harder to reuse core logic between `neuralgraph-api` and `neuralgraph-cli`.

## Decision

Organize the backend as a multi-crate Rust workspace under `crates/`:

- `neuralgraph-core` — shared domain models, errors, config, and traits.
- `neuralgraph-storage` — PostgreSQL (`nodes`, `edges`) and Qdrant adapters.
- `neuralgraph-graph` — graph construction, traversal, and algorithms.
- `neuralgraph-embeddings` — embedding provider abstraction and batching.
- `neuralgraph-ingestion` — document loading, parsing, chunking, and pipeline orchestration.
- `neuralgraph-retrieval` — vector, graph, and hybrid retrieval with reranking.
- `neuralgraph-reasoning` — grounded question answering, citations, claims, and contradiction detection.
- `neuralgraph-api` — Axum HTTP server implementing the shared API contract on `http://localhost:8080`.
- `neuralgraph-cli` — CLI entrypoint reusing the library crates directly.

## Consequences

- **Positive:** Clear dependency boundaries, parallel compilation of independent crates, and straightforward unit testing per subsystem.
- **Positive:** Both `neuralgraph-api` and `neuralgraph-cli` share identical domain and storage logic.
- **Trade-off:** Initial workspace setup requires coordinating shared dependency versions across `Cargo.toml` manifests.
