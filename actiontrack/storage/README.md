# storage
Repository interface: upsert_items, get_item, query, mark_done, list_people, save_ingest_run.
Local adapter (v1) under one configurable data folder. Future database adapter implements the same interface.
Writes are idempotent upserts; ids come from domain, not the store.
