use axum::{
    extract::State,
    http::StatusCode,
    response::{IntoResponse, Response},
    routing::{get, post},
    Json, Router,
};
use chrono::{DateTime, Utc};
use graph_models::{CreateEdge, CreateNode, Edge, EdgeCreated, Graph, Node, NodeCreated};
use serde_json::{json, Value};
use sqlx::{postgres::PgPoolOptions, PgPool};
use std::{env, error::Error};
use uuid::Uuid;

type NodeRow = (Uuid, String, Value, DateTime<Utc>);
type EdgeRow = (Uuid, Uuid, Uuid, f64);

struct ApiError(sqlx::Error);

impl From<sqlx::Error> for ApiError {
    fn from(error: sqlx::Error) -> Self {
        Self(error)
    }
}

impl IntoResponse for ApiError {
    fn into_response(self) -> Response {
        let missing_reference = self.0.as_database_error().and_then(|e| e.code()).as_deref()
            == Some("23503");
        let (status, message) = if missing_reference {
            (StatusCode::BAD_REQUEST, "Source or target node does not exist")
        } else {
            eprintln!("Database operation failed: {}", self.0);
            (StatusCode::INTERNAL_SERVER_ERROR, "Database operation failed")
        };
        (status, Json(json!({ "error": message }))).into_response()
    }
}

async fn create_node(
    State(pool): State<PgPool>,
    Json(request): Json<CreateNode>,
) -> Result<(StatusCode, Json<NodeCreated>), ApiError> {
    let (id, label, created_at): (Uuid, String, DateTime<Utc>) = sqlx::query_as(
        "INSERT INTO nodes (id, label, metadata, created_at) VALUES ($1, $2, $3, $4) \
         RETURNING id, label, created_at",
    )
    .bind(Uuid::new_v4())
    .bind(request.label)
    .bind(request.metadata)
    .bind(Utc::now())
    .fetch_one(&pool)
    .await?;
    Ok((StatusCode::CREATED, Json(NodeCreated { id, label, created_at })))
}

async fn create_edge(
    State(pool): State<PgPool>,
    Json(request): Json<CreateEdge>,
) -> Result<(StatusCode, Json<EdgeCreated>), ApiError> {
    let id = Uuid::new_v4();
    sqlx::query("INSERT INTO edges (id, source_id, target_id, weight) VALUES ($1, $2, $3, $4)")
        .bind(id)
        .bind(request.source_id)
        .bind(request.target_id)
        .bind(request.weight)
        .execute(&pool)
        .await?;
    Ok((StatusCode::CREATED, Json(EdgeCreated { id, status: "ok" })))
}

async fn get_graph(State(pool): State<PgPool>) -> Result<Json<Graph>, ApiError> {
    let mut transaction = pool.begin().await?;
    sqlx::query("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
        .execute(&mut *transaction)
        .await?;
    let nodes: Vec<NodeRow> = sqlx::query_as(
        "SELECT id, label, metadata, created_at FROM nodes ORDER BY created_at, id",
    )
    .fetch_all(&mut *transaction)
    .await?;
    let edges: Vec<EdgeRow> = sqlx::query_as(
        "SELECT id, source_id, target_id, weight::double precision FROM edges ORDER BY id",
    )
    .fetch_all(&mut *transaction)
    .await?;
    transaction.commit().await?;
    Ok(Json(Graph {
        nodes: nodes.into_iter().map(|(id, label, metadata, created_at)| Node {
            id, label, metadata, created_at,
        }).collect(),
        edges: edges.into_iter().map(|(id, source_id, target_id, weight)| Edge {
            id, source_id, target_id, weight,
        }).collect(),
    }))
}

async fn initialize_tables(pool: &PgPool) -> Result<(), sqlx::Error> {
    sqlx::query(
        "CREATE TABLE IF NOT EXISTS nodes (\
         id UUID PRIMARY KEY, label TEXT NOT NULL, metadata JSONB NOT NULL, \
         created_at TIMESTAMPTZ NOT NULL)",
    ).execute(pool).await?;
    sqlx::query(
        "CREATE TABLE IF NOT EXISTS edges (\
         id UUID PRIMARY KEY, source_id UUID NOT NULL REFERENCES nodes(id), \
         target_id UUID NOT NULL REFERENCES nodes(id), weight DOUBLE PRECISION NOT NULL)",
    ).execute(pool).await?;
    Ok(())
}

async fn health_check() -> Json<Value> {
    Json(json!({
        "status": "healthy",
        "service": "NeuralGraph API",
        "version": env!("CARGO_PKG_VERSION")
    }))
}

#[tokio::main]
async fn main() -> Result<(), Box<dyn Error>> {
    let database_url = env::var("DATABASE_URL")?;
    let pool = PgPoolOptions::new().max_connections(10).connect(&database_url).await?;
    initialize_tables(&pool).await?;
    let app = Router::new()
        .route("/health", get(health_check))
        .route("/api/nodes", post(create_node))
        .route("/api/edges", post(create_edge))
        .route("/api/graph", get(get_graph))
        .with_state(pool);
    let listener = tokio::net::TcpListener::bind("127.0.0.1:8080").await?;
    axum::serve(listener, app).await?;
    Ok(())
}
