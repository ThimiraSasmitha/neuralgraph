# Data Flow

This document describes the core runtime data flows in NeuralGraph: the shared graph write/read API, document ingestion, and hybrid GraphRAG querying.

## 1. Graph API Write & Read Flow

```mermaid
sequenceDiagram
    participant Client as Frontend / Client
    participant API as neuralgraph-api (:8080)
    participant Storage as neuralgraph-storage
    participant DB as PostgreSQL

    Client->>API: POST /api/nodes { label, metadata }
    API->>Storage: Insert node
    Storage->>DB: INSERT INTO nodes (id, label, metadata, created_at)
    DB-->>Storage: Persisted node row
    Storage-->>API: Node record
    API-->>Client: 200/201 { id, label, created_at }

    Client->>API: POST /api/edges { source_id, target_id, weight }
    API->>Storage: Insert edge
    Storage->>DB: INSERT INTO edges (id, source_id, target_id, weight)
    DB-->>Storage: Persisted edge row
    Storage-->>API: Edge record
    API-->>Client: 200/201 { id, status: "ok" }

    Client->>API: GET /api/graph
    API->>Storage: Load nodes and edges
    Storage->>DB: SELECT * FROM nodes / SELECT * FROM edges
    DB-->>Storage: Result sets
    Storage-->>API: Graph snapshot
    API-->>Client: 200 { nodes: [...], edges: [...] }
```

## 2. Document Ingestion Pipeline

1. **Load (`neuralgraph-ingestion::loaders`)** — Read raw source documents (Markdown, plain text, PDF, JSON) from local paths (`data/`) or uploads.
2. **Parse & Normalize (`parsers`, `metadata`)** — Extract clean text along with document metadata (source path, title, timestamps).
3. **Chunk (`chunking`)** — Split text into overlapping windows configured via `config/default.toml` (`chunk_size`, `chunk_overlap`).
4. **Embed (`neuralgraph-embeddings`)** — Batch chunks into dense vectors using the configured embedding provider and model.
5. **Extract Entities & Relations (`neuralgraph-graph`)** — Identify candidate nodes and weighted edges representing concepts, entities, and relationships.
6. **Persist (`neuralgraph-storage`)** — Write nodes and edges to PostgreSQL (`nodes`, `edges`) and chunk vectors to Qdrant.

## 3. Hybrid Retrieval & Reasoning Flow

```mermaid
flowchart LR
    Query["User Question"] --> Embed["Embed Query"]
    Embed --> Vector["Qdrant Vector Search\n(top_k_vector)"]
    Query --> Seed["Seed Entity Lookup\n(PostgreSQL nodes)"]
    Seed --> Traverse["Graph Traversal\n(max_traversal_depth)"]
    Vector --> Fusion["Hybrid Fusion & Reranking\n(vector_weight / graph_weight)"]
    Traverse --> Fusion
    Fusion --> Context["Context Assembly"]
    Context --> Reason["Grounded Answering\n& Citations"]
    Reason --> Answer["Answer + Sources"]
```

- **Vector weight and graph weight** default to `0.6` and `0.4` in `config/default.toml`.
- **Reasoning** attaches citations linking each claim back to its source chunk or graph node.
- **Contradiction detection** (`neuralgraph-reasoning::contradictions`) flags conflicting claims across ingested sources when enabled.
