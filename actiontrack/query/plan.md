# query: Plan

Module plan derived from [SPEC.md](SPEC.md). Overall context: see the root `README.md`.

## Purpose
Back `list` and follow-up with filters, sorting and item views.

## Depends on
status, people, storage.

## Interface
`list_items(owner, status, due_before, today)` and `open_and_overdue_for(owner_key)`.

## Key decisions
- Filters combine with AND; `open` excludes overdue.
- `due_before` is strict and excludes no-date items.
- Sort: due ascending, no-date last, owner label, task text.
- Special owners: unassigned, everyone/team, `"priya (ambiguous)"`.

## Test focus
Each filter, combinations, sort ties, special owners.

## Done when
- Every task in [task-list.md](task-list.md) is ticked.
- Behaviour matches [SPEC.md](SPEC.md) and its listed sample cases.
- The module respects the layering rules (no I/O, clock or Gmail access beyond what its spec allows).
