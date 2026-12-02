# report: Plan

Module plan derived from [SPEC.md](SPEC.md). Overall context: see the root `README.md`.

## Purpose
Collect what happened during ingest and print a summary so nothing is skipped silently.

## Depends on
domain (IngestRun).

## Interface
Run collector plus renderer producing the five sections; stored inside the IngestRun.

## Key decisions
- Deterministic order (file name, then line).
- Lists over 20 lines are shortened with "and N more"; full list kept in the run record.
- `--quiet` prints only the summary line; clean runs print "No issues".

## Test focus
Each section, truncation, ordering, quiet mode, clean run.

## Done when
- Every task in [task-list.md](task-list.md) is ticked.
- Behaviour matches [SPEC.md](SPEC.md) and its listed sample cases.
- The module respects the layering rules (no I/O, clock or Gmail access beyond what its spec allows).
