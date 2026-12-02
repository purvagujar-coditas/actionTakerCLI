# followup: Task List

Based on [plan.md](plan.md) and [SPEC.md](SPEC.md). Section: M9a. followup (Dep: M8a, M5)

- [ ] T9a.1 Preconditions: real person with email, at least one open/overdue item; reject `unassigned`, `group:*`, `ambiguous:*`
- [ ] T9a.2 Subject `Action items follow-up: <N> open, <M> overdue`
- [ ] T9a.3 Body: greeting (full name if first name shared), item count line, Overdue section (most overdue first; due date, days late, meeting date/title, source file, "also raised on"), Open section (soonest first, no-date last), closing line
- [ ] T9a.4 Rules: `Fri 10 Oct 2026` date style, unresolved phrase shown, collaborators shown, plain text, done items excluded, deterministic
- [ ] T9a.5 Unit tests: ordering, shared-first-name greeting, unresolved date, collaborators, rejected owner kinds, deterministic output
