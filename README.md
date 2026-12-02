# actiontrack

CLI that ingests a folder of meeting notes (`.md`), extracts action items, resolves owners and due dates, merges repeats across meetings, stores them locally, and supports `list`, `done`, and `followup` (Gmail **draft** only, never send).

Each module under `actiontrack/` has a `SPEC.md` (what), `plan.md` (how) and `task-list.md` (work items). `tests/` follows the same layout.

## Open assumptions

| # | Item | Default taken |
|---|---|---|
| A1 | Implementation language | **Decided: Python 3.11+, standard library where possible** |
| A2 | Gmail access | **Decided: use the Gmail connector (MCP `create_draft` tool).** Isolated behind a single `create_draft` function; fake adapter used for tests. **Claude-mediated:** the Python CLI never talks to Gmail; it writes a draft payload (to, subject, body) for a Claude Code session to turn into a draft via the connector. Exact payload format to be defined in the `mail` SPEC |
| A3 | Storage file format | JSON files in `data/` |
| A4 | Fuzzy similarity metric for dedup | Token similarity after stop-word removal, threshold 0.85; choose one and lock it with tests |
| A5 | Sample `notes/` folder | Present (36 files). Freeze e2e counts after the first verified run |

## Architecture rules

```
cli -> parser -> extractor -> (dates, people) -> dedup -> storage
cli -> query -> status -> storage
cli -> followup -> mail (create_draft only)
cli -> report
config feeds every module; domain is shared by all.
```

- `domain` has no I/O. Only `storage` touches files. Only `mail` touches Gmail. Only `cli` prints or exits.
- `status` and `dates` never read the system clock; "today" and meeting date are parameters.
- Objects are immutable value objects. Overdue is derived at read time, never stored.

## Build order

Each step depends only on earlier ones.

1. **Scaffold** (see tasks below), then `config` and `domain`.
2. `dates`, `status`, `parser` (can run in parallel).
3. `extractor`, `people`, `storage` (storage can start right after `domain`).
4. `dedup`, then `query` and `report`, then `followup` and `mail`.
5. `cli`, then `tests` (e2e, hardening).

## Scaffold tasks

- [x] T0.1 Create package layout `actiontrack/<module>/` for all modules, entry point `actiontrack`
- [x] T0.2 Set up test runner, `tests/unit`, `tests/e2e`, `tests/fixtures`
- [x] T0.3 Add `.gitignore` (`data/`), dev tooling config (lint, format)
- [x] T0.4 Language (A1: Python) and Gmail access path (A2: Claude-mediated via Gmail connector) confirmed

## Ingest pipeline (reference)

1. List folder, keep `.md` (case-insensitive, non-recursive), sort by filename; count others as ignored.
2. Parse each file to ParsedNote or Malformed.
3. Register attendees in the people registry in ingest order; merge directory emails.
4. Extract RawItems; resolve owners and due dates; build Items (ids, flags).
5. Dedup against existing stored items in meeting-date order.
6. `upsert_items` (atomic), save people, save IngestRun with report.
7. Print report; exit 0 unless folder or storage is unusable.

## Risks

| Risk | Mitigation |
|---|---|
| Date grammar has many edge cases | Table-driven tests, one per spec phrase, plus impossible dates |
| Fuzzy merging wrongly joins distinct tasks | Configurable threshold, fuzzy merges reported, "must stay separate" tests |
| Label instability across re-ingest or reordering | Labels stored once, never reassigned; reorder test |
| Half-written store on crash | Atomic temp+rename, `.bak`, corrupt-file refusal |
| Accidentally sending email | Single-operation mail interface, no send import, dedicated test, no CLI flag |
| Draft payload handoff to Claude session is manual | Behind the mail interface; define payload format in `mail` SPEC; fake adapter keeps the rest testable (A2) |

## Definition of done

- All must-cover cases in `tests/SPEC.md` pass; storage contract suite passes.
- Running `ingest` twice on `notes/` gives identical stored data and counts except "already known".
- Each command meets its exit-code and message rules in `actiontrack/cli/SPEC.md`.
- No module violates the architecture rules above.
