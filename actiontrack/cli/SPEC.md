# cli: SPEC

## Purpose
User entry point. Parses arguments, calls the other modules, prints results. Holds no business logic.

## Commands

### `actiontrack ingest <folder>`
- Reads every `.md` file directly in `<folder>` (case-insensitive extension, not recursive), in **sorted filename order** so runs are deterministic.
- Other file types (for example `2026-09-19-offsite-draft.txt`) are ignored and counted as "ignored" in the report.
- Prints the ingest report (report/SPEC.md) at the end.
- Exit code 0 when the run completes, even if some notes were skipped as malformed. Exit code 1 only when the folder does not exist or is not readable, or storage cannot be opened.
- Safe to run repeatedly: the same notes produce the same ids and no duplicates.

### `actiontrack list`
- Flags: `--owner <name|label|email>`, `--status open|done|overdue`, `--due-before <date>`. Flags combine with AND.
- `--due-before` accepts `YYYY-MM-DD`. It excludes items with no due date. The comparison is strictly before.
- Output: a table with id, owner label, task, due date (or `-`), status, number of sources, and flags. Overdue rows show days late.
- Empty result prints "No items match." and exits 0.
- Unknown status value, bad date, or an owner that matches nobody exits 2 with a clear message.
- An ambiguous owner input (for example `--owner priya` when two Priyas exist) exits 2 and lists the matching people with their emails.

### `actiontrack done <id>`
- Marks the item done with `completed_via = cli`.
- Unknown id exits 1 with "No item with id X".
- Already done prints "Already done" and exits 0.
- Accepts a unique prefix of an id (at least 4 characters). An ambiguous prefix exits 2 and lists candidates.

### `actiontrack followup <owner>`
- Resolves the owner the same way as `list --owner`.
- Builds and creates a Gmail **draft** for that owner (followup/SPEC.md, mail/SPEC.md). Never sends.
- Prints the owner, recipient email, number of overdue and open items, and the draft id.
- `--dry-run` prints the subject and body and creates nothing.
- Owner with no open or overdue items: prints "Nothing to follow up for X" and creates no draft, exit 0.
- Owner with no email: exits 2 with instructions to add the email to the people directory.

## Global behaviour
- `--data-dir` and `--today <date>` override config (config/SPEC.md).
- Errors go to stderr, results to stdout.
- Exit codes: 0 success, 1 runtime failure, 2 invalid usage or unresolved owner.
- Never prints a stack trace for expected problems.
