# NeuralGraph Roadmap

High-level delivery milestones for NeuralGraph.

## Phase 1 — Foundation & Shared Contract

- [x] Multi-crate Rust workspace directory layout
- [x] Layered configuration (`config/`), `.env.example`, and Docker setup (`Dockerfile`, `docker-compose.yml`)
- [x] Shared API contract specification (`docs/api/openapi.yaml`) and documentation
- [ ] Populate root and crate `Cargo.toml` workspace dependencies
- [ ] PostgreSQL migrations for `nodes` and `edges`
- [ ] Implement `POST /api/nodes`, `GET /api/graph`, and `POST /api/edges` on `http://localhost:8080`
- [ ] Basic interactive graph explorer in `frontend/`

## Phase 2 — Ingestion & Vector Search

- [ ] Document loaders and parsers (`txt`, `md`, `pdf`, `json`)
- [ ] Chunking and metadata extraction pipeline
- [ ] Embedding provider abstraction (`neuralgraph-embeddings`) and Qdrant integration
- [ ] Automated entity/relationship extraction writing to `nodes` and `edges`
- [ ] CLI commands for ingesting files and inspecting graph stats

## Phase 3 — Hybrid GraphRAG & Reasoning

- [ ] Weighted graph traversal and community/centrality algorithms (`neuralgraph-graph`)
- [ ] Hybrid vector + graph retrieval with configurable fusion weights and reranking
- [ ] Source-grounded Q&A with citations
- [ ] Claim extraction and contradiction detection

## Phase 4 — Production Hardening

- [ ] Authentication, rate limiting, and stricter CORS configuration
- [ ] OpenTelemetry tracing and structured JSON logging in production
- [ ] Incremental graph updates, deduplication, and background ingestion jobs
- [ ] Automated benchmark suite and evaluation harness for GraphRAG quality
