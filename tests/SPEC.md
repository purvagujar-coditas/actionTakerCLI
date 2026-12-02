# tests: SPEC

## Purpose
Defines what must be verified, tied to the real cases in the sample `notes/` folder.

## Layers
- **unit/**: one suite per module, using small hand-written inputs in `fixtures/`.
- **e2e/**: `ingest` over the full sample folder, then `list`, `done`, `followup` (with the fake mail adapter), using a fixed `today`.
- **contract tests for storage**: one suite run against every adapter, so a future database adapter must pass the same tests.

## Must-cover cases
| Area | Case |
|---|---|
| Files | `.txt` ignored; empty file, binary `scratch.md` and `untitled.md` skipped and reported; run exits 0 |
| Headers | markdown header block, YAML front matter, no attendees, unparseable header date with file-name fallback |
| Date formats | ISO, `9 September 2026`, `Monday, 14 September 2026` |
| Exclusions | quoted line, fenced template, HTML comment produce zero items |
| Item forms | `-`, `*`, `+`, `[x]`, `[X]`, nested, `ACTION:`, table row, `@anita:` |
| Owners | `Priya N.` / `Priya S.`; bare Priya with one and with two Priyas; `Anita & Rahul`; `Lena (with Priya)`; `Everyone`, `Team`, `Someone`, `TBD` |
| Labels | `Priya` / `Priya1`, `Rahul` / `Rahul1`, stable across re-ingest and reordered files |
| Dates | every phrase listed in dates/SPEC.md, plus unresolved and impossible dates |
| Dedup | merges listed in dedup/SPEC.md; separate cases listed there stay separate; later `[x]` marks done; re-ingest identical |
| Status | done, overdue, due today, no date; fixed `today` |
| CLI done | persists across re-ingest even when notes still show `[ ]` |
| Follow-up | per owner, overdue first, no-email owner refused, unassigned/group never emailed, never sends |
| Storage | atomic write, corrupt file refused, idempotent upsert |

## Rules
- Tests never use the real clock or the real Gmail connector.
- The e2e test asserts exact counts from the sample folder once they are established, so any parsing regression shows up as a number change.
- A test asserts that the mail module exposes no send operation.
