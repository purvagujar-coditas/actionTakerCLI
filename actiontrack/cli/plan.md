# cli: Plan

Module plan derived from [SPEC.md](SPEC.md). Overall context: see the root `README.md`.

## Purpose
User entry point. Parses arguments, calls other modules, prints results. No business logic.

## Depends on
all other modules.

## Interface
Commands `ingest <folder>`, `list`, `done <id>`, `followup <owner>`; global `--data-dir`, `--today`; `--quiet`, `--dry-run`.

## Key decisions
- Exit codes: 0 success, 1 runtime failure, 2 invalid usage or unresolved owner.
- Errors to stderr, results to stdout, no stack traces for expected problems.
- `ingest` exits 0 even with malformed notes.
- No flag can send mail.

## Test focus
Argument validation, each exit code, table output, prefix handling, dry-run.

## Done when
- Every task in [task-list.md](task-list.md) is ticked.
- Behaviour matches [SPEC.md](SPEC.md) and its listed sample cases.
- The module respects the layering rules (no I/O, clock or Gmail access beyond what its spec allows).
