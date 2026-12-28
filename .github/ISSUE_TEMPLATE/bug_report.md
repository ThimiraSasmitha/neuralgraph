---
name: Bug Report
description: Report a bug or unexpected behavior in NeuralGraph
title: "[Bug]: "
labels: ["bug"]
---

## Description

A clear and concise description of what went wrong.

## Steps to Reproduce

1. Start services (e.g., `docker compose up -d postgres qdrant` and API server)
2. Send request or run command:
   ```sh
   ```
3. Observe error:

## Expected Behavior

What you expected to happen.

## Actual Behavior

What actually happened (include status codes, JSON responses, or logs).

## Environment

- OS:
- Rust version (`rustc --version`):
- Node version (if frontend):
- Deployment mode: [local / docker-compose]
- Relevant config overrides (`APP_ENV`, non-secret env vars):

## Affected Component

- [ ] `neuralgraph-api` / API contract (`POST /api/nodes`, `GET /api/graph`, `POST /api/edges`)
- [ ] `neuralgraph-storage` / PostgreSQL / Qdrant
- [ ] `neuralgraph-graph`
- [ ] `neuralgraph-ingestion` / `neuralgraph-embeddings`
- [ ] `neuralgraph-retrieval` / `neuralgraph-reasoning`
- [ ] `neuralgraph-cli`
- [ ] `frontend`
- [ ] `config` / Docker / docs
