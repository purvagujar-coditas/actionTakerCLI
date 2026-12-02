"""resolve(due_text, meeting_date): turn a due phrase into a date, relative to the meeting.

Pure: the only inputs are the phrase and the meeting date. Never reads the system clock.
The phrase is scanned for date expressions; the leftmost one wins (longest on a tie), so
marker words (by, before, due, until, on, from) and other filler are simply skipped.
"""

import calendar
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, timedelta

from actiontrack.dates.absolute import MONTHS, WEEKDAYS, build_date

STATUS_RESOLVED = "resolved"
STATUS_NONE = "none"
STATUS_UNRESOLVED = "unresolved"

_ROLLOVER_MONTHS = 6
_FRIDAY = 4


@dataclass(frozen=True)
class Resolution:
    date: date | None
    status: str  # resolved | none | unresolved


_NONE = Resolution(None, STATUS_NONE)
_UNRESOLVED = Resolution(None, STATUS_UNRESOLVED)


def _alt(words: list[str]) -> str:
    return "|".join(sorted(map(re.escape, words), key=len, reverse=True))


_MONTH = rf"(?P<month>{_alt(list(MONTHS))})"
_WEEKDAY = rf"(?P<wd>{_alt(list(WEEKDAYS))})"
# "may" is also a common verb ("we may ship by Friday"), so it never counts as a bare month.
_BARE_MONTH = _alt([m for m in MONTHS if m != "may"])


def _word(pattern: str) -> str:
    return rf"(?<![a-z0-9])(?:{pattern})(?![a-z0-9])"


def _normalize(text: str) -> str:
    text = text.lower().replace(",", " ")
    text = re.sub(r"(?<=\d)(?:st|nd|rd|th)\b", "", text)
    return " ".join(text.split())


def _months_before(d: date, months: int) -> date:
    index = d.year * 12 + (d.month - 1) - months
    year, month = divmod(index, 12)
    month += 1
    return date(year, month, min(d.day, calendar.monthrange(year, month)[1]))


def _infer_year(month: int, day: int, meeting: date) -> date | None:
    """Meeting year, or the next one if that lands more than 6 months before the meeting."""
    candidate = build_date(meeting.year, month, day)
    if candidate is None:
        return None
    if candidate < _months_before(meeting, _ROLLOVER_MONTHS):
        return build_date(meeting.year + 1, month, day)
    return candidate


def _monday(d: date) -> date:
    return d - timedelta(days=d.weekday())


# --- expression handlers: (match, meeting_date) -> date | None (None = unresolved) -------------


def _iso(m: re.Match[str], meeting: date) -> date | None:
    return build_date(int(m["y"]), int(m["m"]), int(m["d"]))


def _explicit(day: str, month: str, year: str | None, meeting: date) -> date | None:
    number = MONTHS[month]
    if year:
        return build_date(int(year), number, int(day))
    return _infer_year(number, int(day), meeting)


def _day_month(m: re.Match[str], meeting: date) -> date | None:
    return _explicit(m["day"], m["month"], m["year"], meeting)


def _month_day(m: re.Match[str], meeting: date) -> date | None:
    return _explicit(m["day"], m["month"], m["year"], meeting)


def _mid_month(m: re.Match[str], meeting: date) -> date | None:
    return _infer_year(MONTHS[m["month"]], 15, meeting)


def _bare_month(m: re.Match[str], meeting: date) -> date | None:
    return None  # a month alone is not a deadline


def _next_weekday(m: re.Match[str], meeting: date) -> date | None:
    return _monday(meeting) + timedelta(days=7 + WEEKDAYS[m["wd"].rstrip(".")])


def _weekday(m: re.Match[str], meeting: date) -> date | None:
    ahead = (WEEKDAYS[m["wd"]] - meeting.weekday()) % 7 or 7
    return meeting + timedelta(days=ahead)


def _tomorrow(m: re.Match[str], meeting: date) -> date | None:
    return meeting + timedelta(days=1)


def _today(m: re.Match[str], meeting: date) -> date | None:
    return meeting


def _end_of_week(m: re.Match[str], meeting: date) -> date | None:
    friday = _monday(meeting) + timedelta(days=_FRIDAY)
    return friday if meeting <= friday else meeting


def _end_of_next_week(m: re.Match[str], meeting: date) -> date | None:
    return _monday(meeting) + timedelta(days=7 + _FRIDAY)


def _end_of_month(m: re.Match[str], meeting: date) -> date | None:
    return meeting.replace(day=calendar.monthrange(meeting.year, meeting.month)[1])


_Handler = Callable[[re.Match[str], date], date | None]

_EXPRESSIONS: list[tuple[re.Pattern[str], _Handler]] = [
    (re.compile(_word(r"(?P<y>\d{4})-(?P<m>\d{1,2})-(?P<d>\d{1,2})")), _iso),
    (
        re.compile(_word(rf"(?:{_WEEKDAY} )?(?P<day>\d{{1,2}}) {_MONTH}(?: (?P<year>\d{{4}}))?")),
        _day_month,
    ),
    (
        re.compile(_word(rf"(?:{_WEEKDAY} )?{_MONTH} (?P<day>\d{{1,2}})(?: (?P<year>\d{{4}}))?")),
        _month_day,
    ),
    (re.compile(_word(rf"mid[ -]?{_MONTH}")), _mid_month),
    (re.compile(_word(rf"(?P<month>{_BARE_MONTH})")), _bare_month),
    (re.compile(_word(rf"next {_WEEKDAY}")), _next_weekday),
    (re.compile(_word(_WEEKDAY)), _weekday),
    (re.compile(_word(r"eod tomorrow")), _tomorrow),
    (re.compile(_word(r"tomorrow")), _tomorrow),
    (re.compile(_word(r"eod|today")), _today),
    (re.compile(_word(r"end of (?:the )?week")), _end_of_week),
    (re.compile(_word(r"end of next week")), _end_of_next_week),
    (re.compile(_word(r"end of (?:the )?month")), _end_of_month),
]


def resolve(due_text: str | None, meeting_date: date) -> Resolution:
    """Resolve a due phrase against the meeting date (weeks run Monday to Sunday).

    - blank or missing phrase: status `none`
    - phrase with a recognised date expression: `resolved` with the date
    - anything else (unknown text, impossible date such as 31 Sep, month alone): `unresolved`

    If the phrase holds several date expressions, the first one is used. Relative phrases
    resolve against `meeting_date` whether it came from the header or the file name.
    """
    if due_text is None or not due_text.strip():
        return _NONE
    text = _normalize(due_text)

    best: tuple[int, int, _Handler, re.Match[str]] | None = None
    for pattern, handler in _EXPRESSIONS:
        m = pattern.search(text)
        if m and (best is None or (m.start(), -(m.end() - m.start())) < best[:2]):
            best = (m.start(), -(m.end() - m.start()), handler, m)
    if best is None:
        return _UNRESOLVED
    result = best[2](best[3], meeting_date)
    return Resolution(result, STATUS_RESOLVED) if result else _UNRESOLVED
