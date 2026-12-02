"""actiontrack.dates: due-phrase resolution. Never reads the system clock. See SPEC.md."""

from actiontrack.dates.absolute import leading_weekday, parse_absolute_date
from actiontrack.dates.resolve import (
    STATUS_NONE,
    STATUS_RESOLVED,
    STATUS_UNRESOLVED,
    Resolution,
    resolve,
)

__all__ = [
    "STATUS_NONE",
    "STATUS_RESOLVED",
    "STATUS_UNRESOLVED",
    "Resolution",
    "leading_weekday",
    "parse_absolute_date",
    "resolve",
]
