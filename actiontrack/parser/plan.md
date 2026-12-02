# parser: Plan

Module plan derived from [SPEC.md](SPEC.md). Overall context: see the root `README.md`.

## Purpose
Read one note file into a Note or a Malformed result with a reason. Never raises.

## Depends on
domain, dates (`parse_absolute_date`).

## Interface
`parse(path) -> ParsedNote | Malformed{file, reason}`.

## Key decisions
- Two header styles (markdown block, YAML front matter) normalized to one shape.
- Filename `YYYY-MM-DD` is the date fallback, with a warning; no usable date means Malformed.
- Fenced code, HTML comments and blockquotes are removed while original line numbers are preserved.
- Malformed reasons: empty file, not a text file, no meeting date, unreadable.

## Test focus
Both header styles, missing attendees, unparseable date fallback, every malformed case, zero-item note still valid.

## Done when
- Every task in [task-list.md](task-list.md) is ticked.
- Behaviour matches [SPEC.md](SPEC.md) and its listed sample cases.
- The module respects the layering rules (no I/O, clock or Gmail access beyond what its spec allows).
