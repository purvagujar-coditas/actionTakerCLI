# tests: Plan

Module plan derived from [SPEC.md](SPEC.md). Overall context: see the root `README.md`.

## Purpose
Verify the system against the real sample notes and the must-cover cases.

## Depends on
all modules.

## Interface
unit/ (per module), e2e/ (full run), fixtures/, storage contract suite.

## Key decisions
- Tests never use the real clock or real Gmail.
- e2e uses fixed today 2026-12-02 and the fake mail adapter.
- Exact counts are frozen after the first verified run so regressions show as number changes.

## Test focus
See task list; this module is the tests.

## Done when
- Every task in [task-list.md](task-list.md) is ticked.
- Behaviour matches [SPEC.md](SPEC.md) and its listed sample cases.
- The module respects the layering rules (no I/O, clock or Gmail access beyond what its spec allows).
