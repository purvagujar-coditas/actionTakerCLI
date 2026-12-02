# storage: Plan

Module plan derived from [SPEC.md](SPEC.md). Overall context: see the root `README.md`.

## Purpose
Persist items, people and ingest history behind a repository interface so a database adapter can replace the local one later.

## Depends on
domain, config.

## Interface
`upsert_items`, `get_item`, `find_by_prefix`, `query`, `mark_done`, `upsert_people`, `list_people`, `get_person`, `save_ingest_run`, `get_last_run`.

## Key decisions
- Local adapter: human-readable JSON, atomic temp+rename writes, lock file, `.bak` backup, corrupt files refused with path.
- `schema_version` stored; newer unknown version refused.
- Every write is an upsert; `overdue` is not a storage concept.
- Contract test suite shared by all adapters.

## Test focus
Atomic write, corrupt file refused, idempotent upsert, lock contention, prefix lookup, labels not overwritten.

## Done when
- Every task in [task-list.md](task-list.md) is ticked.
- Behaviour matches [SPEC.md](SPEC.md) and its listed sample cases.
- The module respects the layering rules (no I/O, clock or Gmail access beyond what its spec allows).
