# parser
Reads one .md note into date, attendees (name + optional inline email) and cleaned body lines with original line numbers.
Returns `Malformed{file, reason}` (never raises) for: empty file, not a text file, no meeting date, unreadable file.
A missing date falls back to the file-name date; missing attendees are allowed. Both with a warning. See SPEC.md.

Entry points: `parse(path)` (reads the file) and `parse_bytes(data, file_name)` (pure).
