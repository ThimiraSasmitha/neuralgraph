# Research Notes: Entity & Relationship Extraction

## Goal

Convert unstructured document chunks into clean, deduplicated graph entities (`nodes`) and weighted relationships (`edges`) compatible with the shared schema:

- `nodes (id UUID PK, label TEXT, metadata JSONB, created_at TIMESTAMPTZ)`
- `edges (id UUID PK, source_id UUID, target_id UUID, weight FLOAT)`

## Candidate Extraction Strategies

| Strategy | Strengths | Trade-offs |
| --- | --- | --- |
| **Rule-based / Regex / Dictionary** | Fast, deterministic, zero external cost. | Brittle across domains and paraphrasing. |
| **Local NER Models** (ONNX / small transformers) | Private, low latency, predictable cost. | Limited relation extraction without a second pass. |
| **LLM Structured Extraction** | High recall for both entities and typed relations across domains. | Higher latency, token cost, requires schema validation. |
| **Hybrid Pipeline** | Fast lexical pass + LLM refinement for ambiguous chunks. | Slightly more orchestration complexity. |

## Normalization & Deduplication

Before persisting extracted nodes and edges:

1. **Canonicalize labels** (trim whitespace, normalize casing for lookup while preserving display label).
2. **Store provenance in `metadata`** (`JSONB`), e.g. `source_doc_id`, `chunk_id`, `entity_type`, and confidence score.
3. **Entity resolution** via exact match followed by embedding similarity thresholding against existing nodes in Qdrant.
4. **Edge weighting** normalized into `[0.0, 1.0]` (matching `config/default.toml`'s `graph.min_edge_weight` and `graph.max_edge_weight`), aggregating repeated co-occurrences or extracted relation confidences.

## Open Questions

- Which default entity taxonomy (e.g., `concept`, `person`, `system`, `document`, `claim`) best balances flexibility and UI clarity?
- Should edge deduplication merge parallel edges by summing/decaying weights or store distinct relation types inside an extended schema later?
