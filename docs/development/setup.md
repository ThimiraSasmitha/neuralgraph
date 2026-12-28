# Development Setup

This guide covers setting up a local development environment for NeuralGraph.

## Prerequisites

- **Rust** (stable toolchain with `rustfmt` and `clippy`)
- **Node.js 22+** and `npm` (for `frontend/`)
- **Docker** and **Docker Compose** (for PostgreSQL and Qdrant)
- **Native build tools** (on Linux: `pkg-config`, `libssl-dev`, `protobuf-compiler`; on Windows: Visual Studio Build Tools with C++ workload)

## 1. Environment Configuration

Copy the environment template and adjust values if needed:

```sh
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Key defaults:

- Backend base URL: `http://localhost:8080` (`SERVER_PORT=8080`)
- PostgreSQL: `postgres://neuralgraph:neuralgraph@localhost:5432/neuralgraph`
- Qdrant gRPC / HTTP: `http://localhost:6334` / `http://localhost:6333`
- Frontend API URL: `VITE_API_BASE_URL=http://localhost:8080`

## 2. Start PostgreSQL and Qdrant

```sh
docker compose up -d postgres qdrant
```

Check container health:

```sh
docker compose ps
```

PostgreSQL mounts `migrations/` read-only into `/docker-entrypoint-initdb.d`. Any SQL schema scripts added under `migrations/` run automatically when initializing a fresh database volume.

## 3. Run the Backend API

Once the workspace `Cargo.toml` and crate implementations are ready:

```sh
cargo run --bin neuralgraph-api
```

> **Current starter state:** `crates/neuralgraph-api/src/main.rs` currently serves `GET /health` on `http://127.0.0.1:3000`. The shared contract target is `http://localhost:8080` with `POST /api/nodes`, `GET /api/graph`, and `POST /api/edges`.

## 4. Run the Frontend

```sh
cd frontend
npm install
npm run dev
```

By default, Vite serves on `http://localhost:5173` and calls the backend at `VITE_API_BASE_URL` (`http://localhost:8080`).

## 5. Full Stack via Docker Compose

To build and launch PostgreSQL, Qdrant, the API container, and the frontend together:

```sh
docker compose --profile full up --build
```

## Local Directories

| Path | Purpose | Git Status |
| --- | --- | --- |
| `config/` | Layered TOML configs (`default`, `development`, `production`) | Tracked |
| `data/` | Local datasets and ingested artifacts | Large/local files ignored |
| `models/` | Local embedding or LLM weights | Model binaries ignored |
| `logs/` | Local runtime log output | Ignored |
| `migrations/` | PostgreSQL migrations | Tracked |
