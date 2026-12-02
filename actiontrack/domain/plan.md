# domain: Plan

Module plan derived from [SPEC.md](SPEC.md). Overall context: see the root `README.md`.

## Purpose
Plain shared data objects and identity rules. No I/O, storage or parsing.

## Depends on
none.

## Interface
Frozen dataclasses Note, RawItem, Person, Item, IngestRun; helpers `person_key`, `normalized_task`, `item_id`; special owners `unassigned`, `group:<w>`, `ambiguous:<first>`.

## Key decisions
- Item id = first 8 hex of SHA-256 over `owner_key|normalized_task`, extended to 12 on collision.
- Due date, source, status and meeting date are never part of the id.
- Objects are immutable; dates are calendar dates without time zone.

## Test focus
Same task for different owners gives different ids; changing due date or status keeps the id; normalization cases; collision extension.

## Done when
- Every task in [task-list.md](task-list.md) is ticked.
- Behaviour matches [SPEC.md](SPEC.md) and its listed sample cases.
- The module respects the layering rules (no I/O, clock or Gmail access beyond what its spec allows).
