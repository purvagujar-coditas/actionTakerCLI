"""actiontrack.dates: due-phrase resolution. Never reads the system clock. See SPEC.md.

Only the absolute-date entry points used by the parser are implemented so far
(`parse_absolute_date`, `leading_weekday`). `resolve(due_text, meeting_date)` is still to come.
"""

import re
from datetime import date

_MONTHS = {
    "jan": 1, "january": 1,
    "feb": 2, "february": 2,
    "mar": 3, "march": 3,
    "apr": 4, "april": 4,
    "may": 5,
    "jun": 6, "june": 6,
    "jul": 7, "july": 7,
    "aug": 8, "august": 8,
    "sep": 9, "sept": 9, "september": 9,
    "oct": 10, "october": 10,
    "nov": 11, "november": 11,
    "dec": 12, "december": 12,
}  # fmt: skip

# Monday = 0, matching date.weekday().
_WEEKDAYS = {
    "mon": 0, "monday": 0,
    "tue": 1, "tues": 1, "tuesday": 1,
    "wed": 2, "weds": 2, "wednesday": 2,
    "thu": 3, "thur": 3, "thurs": 3, "thursday": 3,
    "fri": 4, "friday": 4,
    "sat": 5, "saturday": 5,
    "sun": 6, "sunday": 6,
}  # fmt: skip

_ORDINAL = re.compile(r"(?<=\d)(?:st|nd|rd|th)\b")
_ISO = re.compile(r"(\d{4})-(\d{1,2})-(\d{1,2})")
_DAY_MONTH_YEAR = re.compile(r"(\d{1,2}) ([a-z]+) (\d{4})")
_MONTH_DAY_YEAR = re.compile(r"([a-z]+) (\d{1,2}) (\d{4})")


def _normalize(text: str) -> str:
    text = text.lower().replace(",", " ")
    text = _ORDINAL.sub("", text)
    return " ".join(text.split())


def _split_weekday(normalized: str) -> tuple[int | None, str]:
    first, _, rest = normalized.partition(" ")
    weekday = _WEEKDAYS.get(first.rstrip("."))
    if weekday is not None and rest:
        return weekday, rest
    return None, normalized


def leading_weekday(text: str) -> int | None:
    """Weekday (Monday=0) named at the start of an absolute-date string, or None."""
    return _split_weekday(_normalize(text))[0]


def _build(year: int, month: int, day: int) -> date | None:
    try:
        return date(year, month, day)
    except ValueError:  # impossible dates such as 31 Sep
        return None


def parse_absolute_date(text: str) -> date | None:
    """Parse a fully specified date: `2026-09-01`, `9 September 2026`, `September 9, 2026`.

    A leading weekday (`Monday, 14 September 2026`) is ignored; use `leading_weekday` to read it.
    Returns None for anything else, including impossible dates and forms without a year.
    """
    _, body = _split_weekday(_normalize(text))
    if m := _ISO.fullmatch(body):
        return _build(int(m[1]), int(m[2]), int(m[3]))
    if m := _DAY_MONTH_YEAR.fullmatch(body):
        month = _MONTHS.get(m[2])
        return _build(int(m[3]), month, int(m[1])) if month else None
    if m := _MONTH_DAY_YEAR.fullmatch(body):
        month = _MONTHS.get(m[1])
        return _build(int(m[3]), month, int(m[2])) if month else None
    return None


__all__ = ["leading_weekday", "parse_absolute_date"]
