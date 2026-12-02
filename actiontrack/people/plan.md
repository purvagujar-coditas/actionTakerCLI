# people: Plan

Module plan derived from [SPEC.md](SPEC.md). Overall context: see the root `README.md`.

## Purpose
Maintain the people registry and resolve owner phrases to a person, group, ambiguous marker, or unassigned.

## Depends on
domain, storage (registry persistence), config (directory path).

## Interface
Directory loader, registry with stable labels, `resolve_owner(phrase, attendees, registry)`, and CLI-side `lookup_owner(input)`.

## Key decisions
- Labels: first name, then numeric suffix by registration order; never reassigned.
- Email lives in the directory file; mandatory only for follow-up, not ingest.
- Bare shared first name is ambiguous, and rejected in CLI lookups with a candidate list.
- No fuzzy name correction.

## Test focus
Two Priyas and two Rahuls, 9-attendee note, `Anita & Rahul`, `Lena (with Priya)`, same person written several ways, label stability under reordering.

## Done when
- Every task in [task-list.md](task-list.md) is ticked.
- Behaviour matches [SPEC.md](SPEC.md) and its listed sample cases.
- The module respects the layering rules (no I/O, clock or Gmail access beyond what its spec allows).
