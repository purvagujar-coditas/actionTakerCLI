# storage: SPEC

## Purpose
Persist items, people and ingest history behind a **repository interface**, so the local file store used now can be replaced by a database later without changing any other module.

## Repository interface
| Operation | Behaviour |
|---|---|
| `upsert_items(items)` | Insert or update by id. Idempotent. Returns counts of inserted, updated, unchanged. |
| `get_item(id)` | One item or none. Supports unique-prefix lookup via `find_by_prefix(prefix)`. |
| `query(owner_key, recorded_status, due_before)` | Returns matching items. Status `overdue` is **not** a storage concept; the query service filters it using the status engine. |
| `mark_done(id, completed_at)` | Sets recorded status to done, `completed_via = cli`. |
| `upsert_people(people)` / `list_people()` / `get_person(key)` | The registry, including labels and emails. Labels already stored are never overwritten. |
| `save_ingest_run(run)` / `get_last_run()` | Ingest history. |

## Local adapter (v1)
- One data folder from config (default `data/`). Plain-text files, human-readable (a JSON-like format), one for items, one for people, one for ingest runs.
- Writes are **atomic**: write to a temp file in the same folder, then rename. A crash must never leave a half-written store.
- A lock file prevents two processes writing at once. A second process waits briefly, then fails with a clear message.
- A corrupt or unreadable store file is reported with its path. The tool never silently overwrites it. A backup of the previous good version is kept (`.bak`).
- Reads load into memory; this is fine for hundreds of notes and thousands of items.

## Rules for database-readiness
1. Domain code never touches files or paths; only the adapter does.
2. Ids and labels are produced by the domain/people modules, not by the store.
3. Every write goes through `upsert`, never "append".
4. The data shape is flat and relational-friendly: items, item_sources, item_collaborators, people, ingest_runs.
5. Item and person keys are plain strings; dates are ISO strings.
6. Adapter chosen by config. A future database adapter implements the same operations and passes the same contract test suite (tests/unit).
7. No query logic that depends on file layout (no "scan directory" semantics in the interface).

## Concurrency and consistency
- `upsert_items` for one ingest run is all-or-nothing.
- `mark_done` on an already-done item is a no-op.

## Migration
A `schema_version` value is stored. An unknown newer version is refused with a message rather than read incorrectly.

## Non-goals
No remote sync, no multi-user locking beyond the single-writer lock, no encryption.
