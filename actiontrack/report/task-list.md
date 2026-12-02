# report: Task List

Based on [plan.md](plan.md) and [SPEC.md](SPEC.md). Section: M8b. report (Dep: M2)

- [ ] T8b.1 Run collector: counters (files seen, md processed, ignored, parsed, malformed, raw items, inserted, updated, unchanged, merged, fuzzy merges) and per-file results
- [ ] T8b.2 Printed sections: summary line, malformed notes, warnings (filename date, missing attendees, no-email names once, empty-task checkboxes), items needing attention (no owner, group, ambiguous with candidates, no date, unresolved phrase), fuzzy merges
- [ ] T8b.3 Deterministic order (file name, then line); truncate lists over 20 with "and N more"; full list kept in the run record
- [ ] T8b.4 Save report inside IngestRun for re-display
- [ ] T8b.5 `--quiet` summary-only; "No issues" for clean runs
- [ ] T8b.6 Unit tests: each section, truncation, ordering, quiet, clean run
