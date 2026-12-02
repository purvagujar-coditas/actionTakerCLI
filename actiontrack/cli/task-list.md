# cli: Task List

Based on [plan.md](plan.md) and [SPEC.md](SPEC.md). Section: M10. cli (Dep: M1-M9)

- [ ] T10.1 Argument parsing, global flags `--data-dir`, `--today`; exit codes 0/1/2; errors to stderr; no stack traces for expected problems
- [ ] T10.2 `ingest <folder>`: sorted `.md` files (case-insensitive ext, non-recursive), count ignored, run pipeline (parse, extract, resolve, dedup, upsert, save people/run), print report, `--quiet`
- [ ] T10.3 `ingest` exit 1 only for missing/unreadable folder or storage open failure; exit 0 with malformed notes
- [ ] T10.4 `list`: `--owner`, `--status`, `--due-before` with validation; table (id, owner label, task, due or `-`, status, sources count, flags, days late); "No items match."; exit 2 for bad status/date/unknown or ambiguous owner (list candidates with emails)
- [ ] T10.5 `done <id>`: unique prefix (min 4 chars), unknown id exit 1 "No item with id X", "Already done" exit 0, ambiguous prefix exit 2 with candidates, sets `completed_via=cli`
- [ ] T10.6 `followup <owner>`: resolve like `list --owner`, build and create draft, print owner/email/counts/draft id, note that each run creates a new draft; `--dry-run` prints subject and body only
- [ ] T10.7 `followup` edge cases: "Nothing to follow up for X" exit 0; no email exits 2 with instructions to add to people directory; mail failure exit 1 leaving items untouched
- [ ] T10.8 Confirm no CLI flag can send mail
- [ ] T10.9 Unit tests for argument validation and exit codes
