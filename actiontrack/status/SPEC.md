# status: SPEC

## Purpose
Computes an item's effective status from its recorded status, due date and "today". The only place that knows what "overdue" means.

## Function
`effective_status(item, today) -> open | done | overdue` and `days_overdue(item, today) -> integer or none`.

## Rules
1. Recorded status `done` gives `done`, regardless of due date.
2. Recorded status `open` with a due date **strictly before** today gives `overdue`.
3. Recorded status `open` with due date equal to today gives `open` (due today is not late).
4. Recorded status `open` with no due date gives `open`. Items with no date are never overdue, but are marked "no date" in listings and follow-ups.
5. `days_overdue` = today minus due date, only for overdue items.
6. Overdue is **derived at read time** and never stored, so it cannot go stale.

## "Today"
- A parameter, never read inside this module. The CLI passes the system date, or the value of `--today` / config override (used by tests).
- Example: with today = 2026-12-02, every open item from the sample notes is overdue unless it has no date.

## Non-goals
No due-soon warnings, no priority scoring, no time-of-day.
