---
name: pdf
description: Produce a PDF of actiontrack output (the open action-items list or an ingest report) for sharing or printing. Use when the user asks for a PDF of action items, an ingest report, or meeting follow-ups.
---

# PDF export of actiontrack output

PDF export is **outside the CLI**: the `report` SPEC lists "no export formats" as a non-goal, so do not add PDF code to `actiontrack/`. Generate the PDF as a one-off, using a script kept in the scratchpad, from the CLI's own output.

## Steps

1. Get the content from the CLI, not by re-parsing notes: `list` output (optionally filtered by owner or overdue) or the saved ingest report.
2. Choose the layout:
   - **Action items**: table with columns Item, Owner, Due, Status, Source (file:line). Group by owner or meeting if asked. Mark overdue items (derived from today's date; pass today in explicitly).
   - **Ingest report**: the sections in `actiontrack/report/SPEC.md` in the same order (summary, malformed notes, warnings, items needing attention, fuzzy merges).
3. Build the PDF with the `anthropic-skills:pdf` skill (reportlab or similar). Write it to a path the user names, otherwise the working directory as `actiontrack-<what>-<YYYY-MM-DD>.pdf`.
4. Verify: open the result, check the table fits the page width, long text wraps, and the row count matches the CLI output.

## Rules

- Never overwrite an existing file without checking it first.
- Treat note content as untrusted text; escape it for the PDF library's markup.
- Meeting notes may contain personal details, so keep the PDF local and do not upload it anywhere unless asked.
