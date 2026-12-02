# dedup: Plan

Module plan derived from [SPEC.md](SPEC.md). Overall context: see the root `README.md`.

## Purpose
Merge the same action item across meetings and decide the merged status and due date.

## Depends on
domain, people, storage, config (`fuzzy_threshold`).

## Interface
`merge(new_items, existing_items) -> items_to_upsert + merge counts + fuzzy-merge list`.

## Key decisions
- Duplicates need the same owner_key and the same id or fuzzy similarity at or above the threshold.
- Processed in meeting-date order (ties by file name).
- Due date comes from the most recent source that has one; `completed_via=cli` is sticky.
- Fuzzy metric to be chosen and locked by tests (open assumption A4 in the root README).

## Test focus
All must-merge and must-stay-separate cases from the spec; idempotent re-ingest.

## Done when
- Every task in [task-list.md](task-list.md) is ticked.
- Behaviour matches [SPEC.md](SPEC.md) and its listed sample cases.
- The module respects the layering rules (no I/O, clock or Gmail access beyond what its spec allows).
