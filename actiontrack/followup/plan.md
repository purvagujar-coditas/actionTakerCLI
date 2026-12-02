# followup: Plan

Module plan derived from [SPEC.md](SPEC.md). Overall context: see the root `README.md`.

## Purpose
Build the follow-up email subject and plain-text body for one owner. Content only; never sends.

## Depends on
query (`open_and_overdue_for`), people.

## Interface
`compose(owner, item_views, today) -> {subject, body}`.

## Key decisions
- Owner must be a real person with an email and at least one open or overdue item.
- Overdue section first (most overdue first), then open (due soonest first, no-date last).
- Dates printed like `Fri 10 Oct 2026`; output is deterministic.

## Test focus
Ordering, shared-first-name greeting, unresolved date phrase, collaborators, rejected owner kinds, determinism.

## Done when
- Every task in [task-list.md](task-list.md) is ticked.
- Behaviour matches [SPEC.md](SPEC.md) and its listed sample cases.
- The module respects the layering rules (no I/O, clock or Gmail access beyond what its spec allows).
