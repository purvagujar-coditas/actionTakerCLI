# report: SPEC

## Purpose
Collects what happened during an `ingest` run and prints a summary, so nothing is skipped silently.

## Data collected
Per run: folder, started_at, files seen, `.md` files processed, files ignored (non-`.md`), notes parsed, notes skipped as malformed, raw items found, items inserted, items updated, items unchanged, duplicates merged (and which were merged by fuzzy match only).

Per file: file name, result (`parsed` | `malformed` | `ignored`), number of items found, warnings.

## Sections printed
1. **Summary line**: counts above.
2. **Malformed notes (skipped)**: file name and reason. From the samples: empty file, not a text file, no meeting date.
3. **Warnings**:
   - date taken from the file name (`2026-10-03-sales-pipeline.md`)
   - missing attendee list (`2026-09-23-standup.md`)
   - attendees without an email (names listed once, not per note)
   - checkbox lines with empty task text
4. **Items needing attention**, each with source file and line:
   - no owner (`Someone`, `TBD`)
   - group owner (`Everyone`, `Team`)
   - ambiguous owner, with the candidate names (for example bare `Priya` in `2026-09-17-billing-migration-sync.md`)
   - no due date
   - unresolved due phrase (original text shown)
5. **Fuzzy merges**: list for review.

## Rules
- Output order is deterministic: sorted by file name, then line.
- Lists longer than 20 lines are shortened with "and N more", and the full list is written to the run record in storage.
- The report is also saved as part of the IngestRun so it can be shown again.
- `--quiet` prints only the summary line (CLI option).
- A run with zero problems still prints the summary and "No issues".

## Non-goals
No export formats, no email or notifications.
