-- Migration 002: Indexes for graph traversal and metadata queries

CREATE INDEX IF NOT EXISTS idx_edges_source_id ON edges (source_id);
CREATE INDEX IF NOT EXISTS idx_edges_target_id ON edges (target_id);
CREATE INDEX IF NOT EXISTS idx_nodes_created_at ON nodes (created_at DESC);
CREATE INDEX IF NOT EXISTS idx_nodes_metadata_gin ON nodes USING GIN (metadata);
