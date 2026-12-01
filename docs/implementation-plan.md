# CV Match Lab — Implementation Plan

## Goal

Build one local Go service that takes a job description or skills query and returns ranked matches from synthetic CVs. Determine where typo-tolerant matching, semantic retrieval, and hybrid retrieval each perform best.

The first demo accepts pre-extracted text and structured skills. Use English and Vietnamese fixtures. A later iteration can connect an existing OCR pipeline through the same ingestion API.

## Build checklist

- [ ] **Run ONNX from Go.** Pin the Go binding, compatible native ONNX Runtime build, model revision, tokenizer, and file checksums. Run a smoke test on macOS ARM64 before implementing the API. Inspect the selected graph’s input names, shapes, and output signature.
- [ ] **Create PostgreSQL migrations and seed data.** Enable `vector` and `pg_trgm`, add the tables and trigram index, and seed 50 synthetic profiles with English, Vietnamese, and near-match examples.
- [ ] **Implement ingestion.** Accept candidate and skills data, create the searchable summary, generate an embedding, and persist the candidate, skills, and embedding in a single transaction. Repeat ingestion with the same ID to verify an update produces no duplicate.
- [ ] **Implement keyword, semantic, and hybrid search.** Return candidate IDs, evidence, and ranking details. Test typos, exact technologies, paraphrases, and required skills.
- [ ] **Run the evaluation.** Compare all three modes on the same labeled queries. Record ranking results, latency, and failure cases. Package migrations, fixtures, curl examples, and startup commands in the README.

## Architecture

Run PostgreSQL with Docker Compose and the Go process on the Mac initially. Use `net/http`, `pgx/v5`, `pgvector-go`, and an ONNX Runtime Go binding such as `yalue/onnxruntime_go`. Suggested directories are `cmd/api`, `internal/embedding`, `internal/search`, `internal/postgres`, `migrations`, and `fixtures`.

1. **Ingest.** Go validates the payload and constructs a compact title, skills, and experience summary. The tokenizer creates tensor inputs for ONNX Runtime. Go uses the resulting embedding and writes the searchable record to PostgreSQL.
2. **Search.** Go normalizes short skill terms for trigram search and embeds the job description for semantic search. PostgreSQL returns ranked results from the selected retrieval path. Go merges the ranked lists in hybrid mode.

| Component | Job | Example |
| --- | --- | --- |
| pg\_trgm | Compare overlapping character trigrams in skill names and aliases | `PostgreSQl` matches `PostgreSQL` |
| ONNX Runtime | Run the embedding model locally from Go | Turn a Vietnamese or English description into a numeric vector |
| pgvector | Store embeddings and rank by cosine distance | Find a profile describing event streams and delayed-message handling for a JD about event-driven processing |

## Model and tokenizer

Use `intfloat/multilingual-e5-small` as the starter model for English and Vietnamese. It returns 384-dimensional embeddings. Use its matching tokenizer and apply `query: ` to search text and `passage: ` to candidate summaries, including Vietnamese inputs. Follow the model’s token limit of 512. If the graph emits token-level hidden states, apply attention-mask mean pooling and L2 normalization in Go. If it emits sentence embeddings, verify what pooling and normalization the graph already performs.

Store a model fingerprint with each vector. Include the artifact revision, tokenizer, and preprocessing version in the fingerprint. Re-embed all candidates before switching the active model. Verify tokenizer IDs against reference fixtures for Vietnamese accents, punctuation, and labels such as C++ and C#. Verify 384 finite values and a norm near 1. Check that a relevant paraphrase scores above an unrelated text. The Go wrapper uses cgo and requires a compatible shared library for the operating system and architecture.

## Database and retrieval

```sql
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pg_trgm;

CREATE TABLE candidates (
    id uuid PRIMARY KEY,
    title text NOT NULL,
    searchable_summary text NOT NULL,
    embedding vector(384) NOT NULL,
    embedding_model text NOT NULL
);

CREATE TABLE candidate_skills (
    candidate_id uuid NOT NULL REFERENCES candidates(id) ON DELETE CASCADE,
    normalized_skill text NOT NULL,
    PRIMARY KEY (candidate_id, normalized_skill)
);

CREATE INDEX candidate_skills_trgm_idx
    ON candidate_skills USING gin (normalized_skill gin_trgm_ops);
```

- **Keyword.** Search short terms against canonical skill labels and aliases. Use exact matching first and the trigram `%` operator to retrieve fuzzy matches. Rank exact matches first, then use `similarity()`. Evaluate the threshold against typo fixtures. Deduplicate candidates before ranking and count distinct input skills matched. Keep punctuation in canonical labels and require exact matching for short or ambiguous technologies.
- **Semantic.** Use `ORDER BY embedding <=> $1::vector LIMIT $2` for exact cosine search, with an active-model filter. Measure query plans and latency before introducing an HNSW index.
- **Hybrid.** Retrieve up to 30 distinct candidates from each list. Merge them with reciprocal rank fusion using `1 / (60 + rank)` per list. Ranks start at 1 and absent candidates contribute zero. Apply exact mandatory-skill filters within both retrieval queries before limiting. Break ties by candidate ID and return supporting evidence.

## API and demo

| Endpoint | Behavior |
| --- | --- |
| `PUT /v1/candidates/{id}` | Upsert a candidate with title, summary, and skills. Return an error if embedding fails and preserve the previous record. |
| `POST /v1/search` | Accept `query`, optional `skill_terms` and `required_skills`, `mode` (keyword, semantic, hybrid), and `limit`. Return rank, candidate ID, matched skills and contributing ranks or distance where applicable. |
| `GET /healthz` | Report readiness after PostgreSQL connectivity and model initialization succeed. |

Demo payload for `POST /v1/search`:

```json
{
  "query": "Kỹ sư backend xây dựng pipeline xử lý sự kiện theo thời gian thực",
  "skill_terms": ["Golang", "Kafak"],
  "required_skills": ["Golang"],
  "mode": "hybrid",
  "limit": 5
}
```

Seed one relevant Go/Kafka profile, one relevant Go profile that describes streaming with different wording, and one Kafka profile without Go. The demo checks typo recovery, semantic retrieval, and exclusion by the mandatory skill. Treat `Go` and `Golang` as aliases of a single canonical skill during ingestion and filtering.

## Evaluation and completion criteria

Prepare 20 labeled queries across exact skill, typo, paraphrase, cross-language, and mandatory-filter cases. Assign graded relevance to expected matches before running the benchmark. Compare MRR@10 and nDCG@10 across modes. Record p50 and p95 end-to-end latency, plus separate embedding and SQL timings after warm-up. Repeat with a larger synthetic corpus if needed to diagnose search latency.

The POC is complete when a fresh local setup can seed CVs and reproduce the demo, all mandatory-skill cases pass, and the evaluation shows where hybrid retrieval improves or degrades ranking. Use the results to decide which mode to carry into the ATS.

## Article overview · PostgreSQL as a cache, queue, and search engine

The author compared two PostgreSQL 17 configurations on the same hardware. Indexed full-text search showed the largest p95 improvement in isolation. With all workloads running together, the optimized configuration had about 15% higher p95 latency.

| Workload | Baseline → optimized configuration | Reported p95 |
| --- | --- | --- |
| Cache | Regular table → disposable `UNLOGGED` table | 6.00 → 5.24 ms |
| Job queue | Full index → partial index on pending jobs in the `SKIP LOCKED` queue | 5.01 → 5.28 ms |
| Full-text search | `ILIKE` → `tsvector` with GIN | 101.83 → 10.39 ms |
| Notifications | Polling → `LISTEN/NOTIFY` | 6.04 → 4.80 ms |
| Combined load | All four baseline workloads → all four optimized workloads | 5.24 → 6.05 ms |

The rows use different workload profiles. Treat the figures as measurements from the article’s setup and collect local baselines for this POC.

### What to try in the Go POC

- **Search.** Use full-text search for shared terms in CV titles and summaries, `pg_trgm` for misspelled skills such as `Kafak`, and `pgvector` with ONNX embeddings for paraphrases. Compare all three on English and Vietnamese fixtures. The article measured full-text search.
- **Queue.** Store CV embedding jobs in a durable table. Go workers claim jobs with `SKIP LOCKED`. Use notifications to wake workers, periodic polling to catch up after disconnects, and expiring leases to recover jobs after worker crashes.
- **Cache.** Cache query embeddings in an unlogged table to save repeated ONNX inference. Each request still searches the latest candidate records.
- **Benchmark.** Compare search latency with and without concurrent CV ingestion and embedding jobs. Use the measured p95 and ranking quality to decide which features to keep.

[Read the freeCodeCamp article](https://www.freecodecamp.org/news/how-to-use-postgresql-as-a-cache-queue-and-search-engine/)

## Phase 2 · PostgreSQL cache, queue, and full-text search

After the synchronous Go and ONNX demo works, extend it with one PostgreSQL instance serving four roles: durable candidate storage, background-job queue, disposable cache, and search. Keep the original demo as the baseline for the comparison.

| PostgreSQL feature | CV search use | POC acceptance check |
| --- | --- | --- |
| Logged queue and `FOR UPDATE SKIP LOCKED` | Run ONNX candidate embedding in a Go worker. | Two workers claim distinct jobs. A killed worker's job is retried after its lease expires. |
| `LISTEN/NOTIFY` | Wake the worker when a job is committed. | Restart the listener during ingestion. A periodic queue scan picks up work that arrived during the disconnect. |
| `UNLOGGED` table with TTL | Reuse ONNX embeddings for repeated job-description queries. | The second identical request skips inference. Expired or cleared rows cause recomputation. |
| `tsvector` and GIN | Find CVs that share terms with a job description. | Full-text mode produces ranked results for English and Vietnamese fixtures. Record query plans and relevance alongside trigram and vector search. |

### Queue and worker

- [ ] Add a durable `embedding_jobs` table and a partial index on `(available_at, id)` for pending jobs. Store candidate ID, revision, model fingerprint, attempts, lease expiry, and a claim token. Use a unique key on candidate ID, revision, and model fingerprint to deduplicate enqueues.
- [ ] Add opt-in async ingestion to `PUT /v1/candidates/{id}`. In a single transaction, persist the candidate revision and skills, enqueue its embedding job, and notify on a fixed channel with a job ID. Return `202 Accepted` with indexing status. Keep the synchronous path for baseline testing. Allow new candidates to appear in lexical and trigram searches while pending, and include them in vector retrieval once the current revision has an embedding.
- [ ] Claim a due job, mark it running with a fresh token and lease, then commit before inference. Finalize the job and write the embedding in one transaction that verifies the active claim token and candidate revision. Requeue expired claims and transient failures with bounded retries. Mark superseded jobs terminal and expose exhausted attempts as failed. Treat processing as at-least-once and keep writes idempotent.
- [ ] Use a dedicated pgx listener connection, reconnect and scan on startup or reconnect, and keep periodic polling enabled. Notifications carry wake-up hints. The logged queue owns job state.

### Query embedding cache

- [ ] Add `UNLOGGED query_embedding_cache` with a key derived from the model fingerprint and the exact preprocessed query, a `vector(384)` value, and `expires_at`. Start with a 15-minute TTL for the experiment. Look up live entries before inference, upsert on a miss, and periodically delete expired rows in batches.
- [ ] Cache embeddings only. Search still queries the current candidates and applies the current filters on every request. Confirm a model revision produces a separate key and that an empty cache can rebuild from requests.

### Full-text search and hybrid ranking

- [ ] Add a stored generated `tsvector` over the title and summary and index it with GIN. Start with the explicit `simple` configuration for mixed-language fixtures, and test `english` on English-only data. Use the same configuration to build the query with `websearch_to_tsquery`. Rank matches with `ts_rank_cd`.
- [ ] Add `full_text` search mode and benchmark it against a parameterized `ILIKE` baseline, skill trigram search, and exact cosine search. Add full-text results as a third list in a hybrid experiment using the existing reciprocal rank fusion approach. Apply canonical mandatory-skill filters in every path before limiting.
- [ ] Demo three retrieval cases: shared terms in the title or summary, a misspelled technology name, and a paraphrased requirement. Record where Vietnamese tokenization or accented text changes relevance.

### Combined workload benchmark

- [ ] Compare cache disabled, logged cache, and unlogged cache using the same query mix. Compare polling with polling plus notifications on the same queue. Measure search alone, then repeat while ingestion, embedding jobs, and cache expiry run concurrently.
- [ ] Keep hardware, dataset, connection limits, request mix, and warm-up fixed. Record p50 and p95 search latency, throughput, errors, cache hit rate, enqueue-to-searchable latency, queue backlog, CPU, and MRR@10 and nDCG@10. Capture `EXPLAIN (ANALYZE, BUFFERS)` for the search queries. Use the article's experiment design and report local measurements for the POC.

[How to Use PostgreSQL as a Cache, Queue, and Search Engine](https://www.freecodecamp.org/news/how-to-use-postgresql-as-a-cache-queue-and-search-engine/)

## References

- [PostgreSQL pg\_trgm documentation](https://www.postgresql.org/docs/current/pgtrgm.html)
- [pgvector operators and indexing](https://github.com/pgvector/pgvector)
- [Go binding for ONNX Runtime](https://github.com/yalue/onnxruntime_go)
- [Multilingual E5 Small model card and preprocessing](https://huggingface.co/intfloat/multilingual-e5-small)
