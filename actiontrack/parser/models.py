"""Result types returned by the parser."""

from dataclasses import dataclass
from datetime import date

from actiontrack.domain import Person
from actiontrack.domain.models import DATE_FROM_FILENAME, DATE_FROM_HEADER

__all__ = ["DATE_FROM_FILENAME", "DATE_FROM_HEADER", "BodyLine", "Malformed", "ParsedNote"]


@dataclass(frozen=True)
class BodyLine:
    """One surviving body line. `line_no` is 1-based in the original file."""

    line_no: int
    text: str


@dataclass(frozen=True)
class ParsedNote:
    # File name (not full path); the CLI ingests a single folder, non-recursively.
    source_file: str
    meeting_date: date
    date_source: str  # DATE_FROM_HEADER | DATE_FROM_FILENAME
    title: str | None
    attendees: tuple[Person, ...]
    # Everything after the header minus code fences, HTML comments and blockquotes.
    body: tuple[BodyLine, ...]
    warnings: tuple[str, ...]


@dataclass(frozen=True)
class Malformed:
    file: str
    reason: str
