-- Rollback for 002_indexes.sql
DROP INDEX IF EXISTS idx_nodes_metadata_gin;
DROP INDEX IF EXISTS idx_nodes_created_at;
DROP INDEX IF EXISTS idx_edges_target_id;
DROP INDEX IF EXISTS idx_edges_source_id;
