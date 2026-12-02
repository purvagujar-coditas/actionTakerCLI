# query: Task List

Based on [plan.md](plan.md) and [SPEC.md](SPEC.md). Section: M8a. query (Dep: M3b, M5, M6)

- [ ] T8a.1 Filters: `owner` (via people lookup, collaborators not matched), `status` (open excludes overdue; mutually exclusive), `due_before` (strict, excludes no-date)
- [ ] T8a.2 AND combination; no filter returns all
- [ ] T8a.3 Special owners: `unassigned`, `everyone`/`team`, `"priya (ambiguous)"`
- [ ] T8a.4 Sort: due asc, no-date last, owner label, task text; deterministic
- [ ] T8a.5 Item views with `effective_status` and `days_overdue`
- [ ] T8a.6 `open_and_overdue_for(owner_key)` sorted overdue first
- [ ] T8a.7 Unit tests for each filter, combos, sort ties, special owners
