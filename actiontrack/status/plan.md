# status: Plan

Module plan derived from [SPEC.md](SPEC.md). Overall context: see the root `README.md`.

## Purpose
Only place that defines what overdue means.

## Depends on
domain.

## Interface
`effective_status(item, today)` and `days_overdue(item, today)`.

## Key decisions
- Done wins over due date; due today is open; no date is never overdue.
- Overdue is derived at read time and never stored.
- `today` is always a parameter, never read here.

## Test focus
Done, overdue, due today, no date, with fixed today 2026-12-02.

## Done when
- Every task in [task-list.md](task-list.md) is ticked.
- Behaviour matches [SPEC.md](SPEC.md) and its listed sample cases.
- The module respects the layering rules (no I/O, clock or Gmail access beyond what its spec allows).
