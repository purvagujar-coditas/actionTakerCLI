# parser: SPEC

## Purpose
Reads one meeting-note file and produces a Note (header fields plus the raw body) or a Malformed result with a reason. It never raises for a bad file.

## Input
A file path. Only `.md` files reach the parser; the CLI filters the rest.

## Output
`ParsedNote` or `Malformed{file, reason}`.

## Supported header formats
1. **Markdown header block**: a `# Meeting: <title>` line, then `Date: ...` and `Attendees: ...` lines.
2. **YAML front matter**: a `---` block with `title`, `date`, `attendees: [A, B, C]` (as in `2026-09-16-standup.md`).

Both are treated the same after parsing. Field names are case-insensitive.

## Meeting date
- Accepted forms (examples from the samples): `2026-09-01`, `9 September 2026`, `Monday, 14 September 2026`. Day-of-week prefixes are ignored. An explicit weekday that disagrees with the date produces a warning; the date wins.
- If the header date is missing or unparseable (for example `sometime last week` in `2026-10-03-sales-pipeline.md`), fall back to a `YYYY-MM-DD` prefix in the file name. The note is kept with `date_source = filename` and a warning.
- If there is neither a usable header date nor a usable file-name date, the note is **Malformed** ("no meeting date").

## Attendees
- Comma-separated names, or a YAML list.
- Each attendee may carry an inline email: `Priya Nair <priya.nair@example.com>`. Inline emails are optional; the people directory is the main source (people/SPEC.md).
- A missing Attendees field is allowed (`2026-09-23-standup.md`). The note is kept with an empty attendee list and a warning. Owner resolution then falls back as described in people/SPEC.md.
- Duplicate names in one list are collapsed.

## Body
Everything after the header. The parser removes the regions that must never produce items and passes the rest to the extractor with original line numbers preserved:
- fenced code blocks (three backticks), including the auditor template in `2026-10-09-security-review.md`
- HTML comments `<!-- ... -->`, single or multi-line
- blockquote lines starting with `>` (the quoted customer-success wish in `2026-09-21-incident-review.md`)

## Malformed conditions (skip and report, never crash)
| Condition | Example | Reason text |
|---|---|---|
| Empty or whitespace-only file | `2026-09-09-notes-final-v2.md` | empty file |
| Binary or non-text content (NUL bytes, invalid encoding, image signature) | `scratch.md` | not a text file |
| No usable meeting date from header or file name | `untitled.md` | no meeting date |
| File unreadable (permissions, locked) | | unreadable: <os reason> |

A note with a date but **zero** action items is valid (not malformed). It simply contributes nothing.

## Encoding
UTF-8, with or without BOM. Anything else is treated as non-text. Line endings CRLF or LF.

## Non-goals
Does not read action items (extractor), resolve due dates (dates) or match owners (people).
