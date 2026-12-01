# CV Match Lab

CV Match Lab is a Go proof of concept for matching job descriptions and skill queries against CVs using PostgreSQL and local ONNX inference. It will compare search relevance and latency on synthetic English and Vietnamese CVs.

**Status:** Planning. The [implementation plan](docs/implementation-plan.md) contains the proposed architecture, SQL schema, API contracts, demo payload, and evaluation criteria.

## Search modes

| Mode | PostgreSQL feature | Example |
| --- | --- | --- |
| Fuzzy skill search | `pg_trgm` | Find `Kafka` when the query says `Kafak`. |
| Semantic search | `pgvector` and ONNX embeddings | Find CVs describing event streaming when a job description asks for event-driven processing. |
| Full-text search | `tsvector` with a GIN index | Find shared terms in CV titles and summaries. Planned for Phase 2. |
| Hybrid search | Reciprocal rank fusion in Go | Combine ranked results after applying mandatory skill filters. |

## Build plan

1. **Local search baseline.** Run ONNX Runtime from Go on Apple Silicon. Use Multilingual E5 Small to produce 384-dimensional embeddings. Build synchronous CV ingestion and compare fuzzy, semantic, and hybrid search using PostgreSQL and synthetic fixtures.
2. **PostgreSQL extensions to the workflow.** Add full-text search, a durable background embedding queue with `SKIP LOCKED`, worker wake-ups with `LISTEN/NOTIFY`, and a query embedding cache in an `UNLOGGED` table with a TTL.
3. **Evaluation.** Measure ranking quality and p95 search latency. Repeat the benchmark while Go workers ingest and embed new CVs to see how the shared database performs under concurrent load.

## Planned API

| Endpoint | Purpose |
| --- | --- |
| `PUT /v1/candidates/{id}` | Ingest or update a CV summary and structured skills. |
| `POST /v1/search` | Search by job description or skill query, with optional mandatory skills. |
| `GET /healthz` | Check PostgreSQL connectivity and model readiness. |
