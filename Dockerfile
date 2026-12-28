# syntax=docker/dockerfile:1.7

# ---------------------------------------------------------------------------
# Build Stage — Compile the NeuralGraph API binary
# ---------------------------------------------------------------------------
FROM rust:1.85-bookworm AS builder

WORKDIR /app

# Install native build dependencies (OpenSSL, pkg-config, protobuf for gRPC/Qdrant)
RUN apt-get update && apt-get install -y --no-install-recommends \
    pkg-config \
    libssl-dev \
    protobuf-compiler \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Copy workspace manifests and crate sources.
# Note: Build assumes the root Cargo.toml workspace and member manifests are populated.
COPY Cargo.toml ./
COPY crates ./crates
COPY migrations ./migrations

# Cache Cargo registry/git downloads and build the API server in release mode.
RUN --mount=type=cache,target=/usr/local/cargo/registry \
    --mount=type=cache,target=/usr/local/cargo/git \
    --mount=type=cache,target=/app/target \
    cargo build --release --bin neuralgraph-api && \
    cp /app/target/release/neuralgraph-api /usr/local/bin/neuralgraph-api

# ---------------------------------------------------------------------------
# Runtime Stage — Minimal Debian image running as non-root user
# ---------------------------------------------------------------------------
FROM debian:bookworm-slim AS runtime

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    libssl3 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create unprivileged application user and runtime directories
RUN groupadd --system neuralgraph && \
    useradd --system --gid neuralgraph --create-home --home-dir /app neuralgraph && \
    mkdir -p /app/config /app/data /app/logs /app/models /app/migrations && \
    chown -R neuralgraph:neuralgraph /app

WORKDIR /app

COPY --from=builder /usr/local/bin/neuralgraph-api /usr/local/bin/neuralgraph-api
COPY --chown=neuralgraph:neuralgraph config ./config
COPY --chown=neuralgraph:neuralgraph migrations ./migrations

USER neuralgraph

ENV APP_ENV=production \
    SERVER_HOST=0.0.0.0 \
    SERVER_PORT=8080 \
    DATA_DIR=/app/data \
    MODELS_DIR=/app/models \
    LOG_DIR=/app/logs \
    RUST_LOG=info

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -fsS http://127.0.0.1:8080/health || exit 1

ENTRYPOINT ["/usr/local/bin/neuralgraph-api"]
