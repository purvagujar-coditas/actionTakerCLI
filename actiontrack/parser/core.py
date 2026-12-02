"""parse(path) and parse_bytes(data, name): one note file in, ParsedNote or Malformed out."""

import codecs
import re
from datetime import date
from pathlib import Path

from actiontrack.dates import leading_weekday, parse_absolute_date
from actiontrack.parser.body import clean_body
from actiontrack.parser.header import build_attendees, extract_header
from actiontrack.parser.models import (
    DATE_FROM_FILENAME,
    DATE_FROM_HEADER,
    Malformed,
    ParsedNote,
)

_WEEKDAY_NAMES = (
    "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday",
)  # fmt: skip
_FILENAME_DATE = re.compile(r"(\d{4})-(\d{2})-(\d{2})(?!\d)")
# Leading bytes of common binary formats: PNG, JPEG, GIF, PDF, ZIP.
_BINARY_SIGNATURES = (b"\x89PNG", b"\xff\xd8\xff", b"GIF87a", b"GIF89a", b"%PDF-", b"PK\x03\x04")


def parse(path: str | Path) -> ParsedNote | Malformed:
    """Read one note file. Never raises for a bad file; returns Malformed with a reason."""
    p = Path(path)
    try:
        data = p.read_bytes()
    except OSError as exc:
        return Malformed(p.name, f"unreadable: {exc.strerror or exc}")
    return parse_bytes(data, p.name)


def parse_bytes(data: bytes, file_name: str) -> ParsedNote | Malformed:
    """Parse raw file content. Pure: no I/O. `file_name` is used for the date fallback."""
    decoded = _decode(data)
    if isinstance(decoded, Malformed):
        return Malformed(file_name, decoded.reason)
    return _parse_text(decoded, file_name)


def _decode(data: bytes) -> str | Malformed:
    body = data[len(codecs.BOM_UTF8) :] if data.startswith(codecs.BOM_UTF8) else data
    if not body.strip():
        return Malformed("", "empty file")
    if b"\x00" in body or body.startswith(_BINARY_SIGNATURES):
        return Malformed("", "not a text file")
    try:
        text = body.decode("utf-8")
    except UnicodeDecodeError:
        return Malformed("", "not a text file")
    if not text.strip():
        return Malformed("", "empty file")
    return text


def _split_lines(text: str) -> list[str]:
    # Only CRLF, LF and lone CR end a line, so numbers match what an editor shows.
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return lines


def _filename_date(file_name: str) -> date | None:
    m = _FILENAME_DATE.match(file_name)
    if not m:
        return None
    try:
        return date(int(m[1]), int(m[2]), int(m[3]))
    except ValueError:
        return None


def _parse_text(text: str, file_name: str) -> ParsedNote | Malformed:
    lines = _split_lines(text)
    header = extract_header(lines)
    warnings = list(header.warnings)

    meeting_date: date | None = None
    date_source = DATE_FROM_HEADER
    if header.date_text:
        meeting_date = parse_absolute_date(header.date_text)
        if meeting_date is not None:
            weekday = leading_weekday(header.date_text)
            if weekday is not None and weekday != meeting_date.weekday():
                warnings.append(
                    f"header date {header.date_text!r} names {_WEEKDAY_NAMES[weekday]} but "
                    f"{meeting_date.isoformat()} is a {_WEEKDAY_NAMES[meeting_date.weekday()]}; "
                    "using the date"
                )
        problem = f"unparseable header date {header.date_text!r}"
    else:
        problem = "no header date"
    if meeting_date is None:
        meeting_date = _filename_date(file_name)
        if meeting_date is None:
            return Malformed(file_name, "no meeting date")
        date_source = DATE_FROM_FILENAME
        warnings.append(f"{problem}; using file-name date {meeting_date.isoformat()}")

    attendees, att_warnings = build_attendees(header.attendee_entries or ())
    warnings.extend(att_warnings)
    if not attendees:
        warnings.append("no attendees listed")

    body, body_warnings = clean_body(lines, header.body_start)
    warnings.extend(body_warnings)

    return ParsedNote(
        source_file=file_name,
        meeting_date=meeting_date,
        date_source=date_source,
        title=header.title,
        attendees=attendees,
        body=body,
        warnings=tuple(warnings),
    )
