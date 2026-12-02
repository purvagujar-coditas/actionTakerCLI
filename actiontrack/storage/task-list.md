# storage: Task List

Based on [plan.md](plan.md) and [SPEC.md](SPEC.md). Section: M6. storage (Dep: M2, M1)

- [ ] T6.1 Define repository interface: `upsert_items`, `get_item`, `find_by_prefix`, `query`, `mark_done`, `upsert_people`, `list_people`, `get_person`, `save_ingest_run`, `get_last_run`
- [ ] T6.2 Local adapter: JSON files for items, people, runs in `data_dir`, flat relational-friendly shape (items, item_sources, item_collaborators, people, ingest_runs)
- [ ] T6.3 Atomic writes (temp file in same folder, then rename)
- [ ] T6.4 Lock file: brief wait then clear failure message
- [ ] T6.5 Corrupt/unreadable store: report path, never overwrite; keep `.bak` of previous good version
- [ ] T6.6 `schema_version` stored; refuse unknown newer version
- [ ] T6.7 `upsert_items` all-or-nothing, returns inserted/updated/unchanged; `mark_done` no-op if already done
- [ ] T6.8 Labels already stored never overwritten in `upsert_people`
- [ ] T6.9 Adapter selected via config `storage_backend`
- [ ] T6.10 **Contract test suite** runnable against any adapter; run it for the local adapter
- [ ] T6.11 Tests: atomic write (simulated crash), corrupt file refused, idempotent upsert, lock contention, prefix lookup
