"""actiontrack.parser: read one meeting-note file into a ParsedNote or Malformed. See SPEC.md."""

from actiontrack.parser.core import parse, parse_bytes
from actiontrack.parser.models import (
    DATE_FROM_FILENAME,
    DATE_FROM_HEADER,
    BodyLine,
    Malformed,
    ParsedNote,
)

__all__ = [
    "DATE_FROM_FILENAME",
    "DATE_FROM_HEADER",
    "BodyLine",
    "Malformed",
    "ParsedNote",
    "parse",
    "parse_bytes",
]
