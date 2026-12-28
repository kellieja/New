# Postgres

## Slow query

1. Get the schema, indexes, row counts and `EXPLAIN (ANALYZE, BUFFERS)`. `ANALYZE` runs the query: wrap writes in a transaction and roll back, and avoid heavy runs on production.
2. Find the costly node: large buffer reads, estimates far from actual rows, sorts spilling to disk, or a cast or function that stops an index being used.
3. Fix in this order: stale statistics, the query, then an index. Replace large `OFFSET` paging with keyset paging, and per-row subqueries with joins.
4. State the plan you expect, then run it and compare. Mention what a new index costs on writes.

## Safe migration

- Set `lock_timeout` so a blocked migration fails instead of queueing all traffic behind it.
- `CREATE INDEX CONCURRENTLY` cannot run inside a transaction, so turn off the migration tool's wrapper. If it fails it leaves an invalid index: drop that before retrying.
- Rename or change a type in steps: add the new column, write to both, backfill in batches, switch reads, then drop the old one in a later release.
- Add constraints as `NOT VALID`, then `VALIDATE CONSTRAINT` separately.
- Give the rollback for each step, and say which steps can't be undone.
- Test on a copy. Never run a migration on production without the user's go-ahead.
