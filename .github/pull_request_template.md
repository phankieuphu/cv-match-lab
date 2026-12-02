## Summary

<!-- What does this PR change, and why? -->

## Type of change

- [ ] Feature
- [ ] Bug fix
- [ ] Database schema / migration
- [ ] Search or embedding (pg_trgm, pgvector, full-text, hybrid ranking, ONNX)
- [ ] Refactor
- [ ] Docs
- [ ] Tooling / CI

## Changes

-

## Database impact

<!-- Delete this section if there is no schema change. -->

- [ ] New or changed tables, columns, or indexes are described above
- [ ] The migration can be applied to an existing database
- [ ] Required extensions are listed (e.g. `pg_trgm`, `vector`)

## How to test

<!-- Commands to run and the result you expect. -->

```sh

```

## Search quality and latency

<!-- Required if search, ranking, or embeddings changed. Otherwise write "N/A". -->

| Mode | Before | After |
| --- | --- | --- |
| | | |

## Checklist

- [ ] `go build ./...` and `go test ./...` pass
- [ ] `gofmt` / `go vet` show no issues
- [ ] SQL files end statements with `;` and apply cleanly
- [ ] README or `docs/implementation-plan.md` updated if behavior or the API changed
- [ ] Test fixtures contain synthetic CV data only, no real personal data

## Related

<!-- Issues, plan sections, or follow-up PRs. -->
