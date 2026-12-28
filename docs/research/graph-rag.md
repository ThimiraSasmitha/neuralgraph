# Research Notes: GraphRAG & Hybrid Retrieval

## Motivation

Pure vector similarity search retrieves semantically similar chunks, but often misses multi-hop connections, structural context, and conflicting claims spread across separate documents. GraphRAG combines dense vector retrieval (Qdrant) with structured traversal over the knowledge graph (`nodes` and `edges` in PostgreSQL).

## Retrieval Pipeline Design

1. **Vector Search (`neuralgraph-retrieval::vector`)**
   - Embed the user query with the same model used during ingestion (`embeddings.model`).
   - Query Qdrant for the top `top_k_vector` chunks (default: `10`).
2. **Graph Expansion (`neuralgraph-retrieval::graph`)**
   - Map top chunk/entity hits and query terms to seed nodes in PostgreSQL.
   - Traverse outward up to `max_traversal_depth` hops (default: `3`), prioritizing higher `weight` edges.
3. **Hybrid Scoring (`neuralgraph-retrieval::hybrid`)**
   - Combine normalized vector similarity and graph proximity/importance scores using configurable weights (`vector_weight = 0.6`, `graph_weight = 0.4` in `config/default.toml`).
   - Reciprocal Rank Fusion (RRF) provides a simple, scale-free baseline before introducing learned reranking.
4. **Reranking & Context Assembly (`reranking`, `context`)**
   - Deduplicate overlapping chunks, trim to the reasoning token budget, and preserve provenance IDs for citations.
5. **Grounded Answering (`neuralgraph-reasoning`)**
   - Generate answers constrained to the assembled context.
   - Emit structured citations referencing source documents and supporting graph nodes.
   - Surface potential contradictions across retrieved claims.

## Evaluation Metrics

- **Retrieval:** Recall@k, MRR, and multi-hop path coverage.
- **Faithfulness:** Citation precision and unsupported-claim rate.
- **Latency:** Separate budgets for embedding, Qdrant lookup, graph traversal, and LLM synthesis.
