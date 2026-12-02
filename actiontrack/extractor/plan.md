# extractor: Plan

Module plan derived from [SPEC.md](SPEC.md). Overall context: see the root `README.md`.

## Purpose
Find action-item lines and split each into owner phrase, task text and due phrase (raw text only).

## Depends on
parser output (cleaned lines with line numbers), domain RawItem.

## Interface
`extract(note_body_lines) -> [RawItem] + warnings`.

## Key decisions
- Line-pattern based; the `## Action items` heading is not required.
- Owner phrase is the text before the first standalone `to`, `@name`, or the table Owner cell.
- Due markers: by, before, due, until, on, from; `for` is not a marker.
- No date arithmetic, no owner matching, no dedup.

## Test focus
Every item form, not-item cases, edge cases from sample notes (quote, fence, comment give zero items; mixed bullets; empty-task warning).

## Done when
- Every task in [task-list.md](task-list.md) is ticked.
- Behaviour matches [SPEC.md](SPEC.md) and its listed sample cases.
- The module respects the layering rules (no I/O, clock or Gmail access beyond what its spec allows).
