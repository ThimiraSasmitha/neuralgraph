-- Migration 002: Indexes for graph traversal and metadata queries

CREATE INDEX IF NOT EXISTS idx_edges_source_id ON edges (source_id);
