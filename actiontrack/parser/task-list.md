# parser: Task List

Based on [plan.md](plan.md) and [SPEC.md](SPEC.md). Section: M3c. parser (Dep: M2, T3a.7)

- [x] T3c.1 Read file as UTF-8 with/without BOM, CRLF/LF; detect NUL bytes, invalid encoding, image signature as "not a text file"
- [x] T3c.2 Malformed results: `empty file`, `not a text file`, `no meeting date`, `unreadable: <reason>`; never raise
- [x] T3c.3 Markdown header block (`# Meeting:`, `Date:`, `Attendees:`), case-insensitive fields
- [x] T3c.4 YAML front matter (`title`, `date`, `attendees: [..]`)
- [x] T3c.5 Meeting date parsing; weekday prefix ignored; weekday/date mismatch warning (date wins)
- [x] T3c.6 Filename `YYYY-MM-DD` fallback with `date_source = filename` and warning; malformed if neither works
- [x] T3c.7 Attendees: comma list or YAML list, inline `Name <email>`, dedupe, missing field allowed with warning
- [x] T3c.8 Body cleaning preserving original line numbers: fenced code, HTML comments (single/multi-line), `>` blockquotes
- [x] T3c.9 Unit tests on fixtures: both header styles, no attendees, unparseable date fallback, each malformed case, zero-item note is valid
