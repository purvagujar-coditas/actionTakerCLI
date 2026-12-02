# dates: Plan

Module plan derived from [SPEC.md](SPEC.md). Overall context: see the root `README.md`.

## Purpose
Turn a due phrase into a calendar date relative to the meeting date, or report `unresolved`/`none`.

## Depends on
domain.

## Interface
`resolve(due_text, meeting_date) -> {date|none, status}` and `parse_absolute_date(text)` (absolute forms only, used for header dates).

## Key decisions
- Table-driven phrase grammar; weeks run Monday to Sunday.
- Never reads the system clock, so ingest is repeatable.
- First date expression in a phrase wins; impossible dates and month-only phrases are unresolved.
- Weekday phrases resolve to the first such weekday strictly after the meeting date.

## Test focus
All 20 sample phrases in the spec, year roll-over (more than 6 months before meeting date), `date_from_filename` handling, impossible and unresolved inputs.

## Done when
- Every task in [task-list.md](task-list.md) is ticked.
- Behaviour matches [SPEC.md](SPEC.md) and its listed sample cases.
- The module respects the layering rules (no I/O, clock or Gmail access beyond what its spec allows).
