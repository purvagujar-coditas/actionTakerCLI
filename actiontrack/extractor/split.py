"""Split the text of one item line into owner phrase, task text and due phrase.

Everything here is raw text handling: no date arithmetic and no owner matching. Due markers
only count when a date-looking expression follows, so "by 10%", "on-call" and "before the
next review" stay in the task.
"""

import re
from dataclasses import dataclass

from actiontrack.dates.absolute import MONTHS, WEEKDAYS

DUE_MARKERS = ("by", "before", "due", "until", "on", "from")
# Words that, right before a trailing date, mean it describes the thing rather than a deadline.
_NOT_A_DEADLINE_BEFORE = frozenset({"for", "of", "in", "during", "after", "since"})
_CLAUSE_MAX_WORDS = 3


@dataclass(frozen=True)
class Split:
    owner_text: str | None
    task_text: str
    due_text: str | None


def _alt(words) -> str:
    return "|".join(sorted(map(re.escape, words), key=len, reverse=True))


_MONTH = _alt(MONTHS)
# "may" is also a verb, so it is only a month when a day number goes with it.
_BARE_MONTH = _alt(m for m in MONTHS if m != "may")
_WEEKDAY = _alt(WEEKDAYS)
_ORD = r"(?:st|nd|rd|th)?"
_YEAR = r"(?:,?\s+\d{4})?"
_ISO = r"\d{4}-\d{1,2}-\d{1,2}"
_DAY_MONTH = rf"(?:(?:{_WEEKDAY})\.?,?\s+)?\d{{1,2}}{_ORD}\s+(?:of\s+)?(?:{_MONTH})\.?{_YEAR}"
_MONTH_DAY = rf"(?:(?:{_WEEKDAY})\.?,?\s+)?(?:{_MONTH})\.?\s+\d{{1,2}}{_ORD}{_YEAR}"

# What may follow a due marker. Longer forms first: alternation takes the first that fits.
_DATE_EXPR = "|".join(
    [
        _ISO,
        _DAY_MONTH,
        _MONTH_DAY,
        rf"mid[ -]?(?:{_MONTH})",
        rf"(?:{_BARE_MONTH})",
        r"eod(?:\s+tomorrow)?|today|tomorrow|tonight",
        r"(?:the\s+)?end\s+of\s+(?:the\s+|next\s+)?(?:week|month|day|quarter|year)",
        rf"(?:next|this)\s+(?:week|month|{_WEEKDAY})",
        rf"(?:{_WEEKDAY})",
    ]
)
_END = r"(?![\w%])"

_DUE = re.compile(
    rf"(?<![\w-])(?P<marker>{'|'.join(DUE_MARKERS)})\s+(?P<expr>(?:{_DATE_EXPR}){_END})",
    re.IGNORECASE,
)
_TRAILING_DATE = re.compile(
    rf"(?<![\w-])(?P<expr>(?:{_ISO}|{_DAY_MONTH}|{_MONTH_DAY}|eod(?:\s+tomorrow)?|tomorrow|today)"
    rf"{_END})[\s.]*$",
    re.IGNORECASE,
)
# A separator that can introduce a deadline clause: dash/em dash/semicolon, or a comma.
_SEPARATOR = re.compile(r"\s[-–—]\s|[–—;,]")
_STRIP = " \t-–—,;:"
_TO = re.compile(r"(?<!\S)to(?!\S)", re.IGNORECASE)
_AT_NAME = re.compile(r"@(?P<name>[^\s:]+):\s*(?P<rest>.*)")
_AT_TOKEN = re.compile(r"(?<!\S)@[\w][\w.\-]*\w|(?<!\S)@\w")


def _collapse(text: str) -> str:
    return " ".join(text.split())


def clean_task(text: str) -> str:
    """Collapse whitespace and trim separators (` - `, dashes, commas, semicolons, colons)."""
    return _collapse(text).strip(_STRIP).strip()


def _clause_start(text: str, marker_start: int, marker: str) -> int:
    """Where the due phrase really begins, pulling in a short lead-in such as "results".

    "survey, results due 15 October" and "cut costs - proposal by 2026-10-09" keep the lead-in
    with the due phrase. A comma only qualifies before "due"; "confirm X, Y by Friday" must not
    swallow Y. Returns the index of the separator that opens the clause, else `marker_start`.
    """
    last = None
    for sep in _SEPARATOR.finditer(text, 0, marker_start):
        last = sep
    if last is None:
        return marker_start
    words = len(text[last.end() : marker_start].split())
    if words > _CLAUSE_MAX_WORDS:
        return marker_start
    if last.group().strip() == "," and marker.lower() != "due" and words > 0:
        return marker_start
    return last.start()


def split_due(task: str) -> tuple[str, str | None]:
    """Split `task` into (task text, due phrase). The due phrase keeps its marker word."""
    text = _collapse(task)
    m = _DUE.search(text)
    if m:
        start = _clause_start(text, m.start(), m["marker"])
        lead = text[start : m.start()].strip(_STRIP)
        due = _collapse(f"{lead} {text[m.start() : m.end()]}")
        return clean_task(f"{text[:start]} {text[m.end() :]}"), due
    t = _TRAILING_DATE.search(text)
    if t:
        previous = re.search(r"(\w+)\W*$", text[: t.start()])
        if not previous or previous[1].lower() not in _NOT_A_DEADLINE_BEFORE:
            return clean_task(text[: t.start()]), t["expr"]
    return clean_task(text), None


def _find_to(text: str) -> re.Match[str] | None:
    """First standalone `to` that is not inside parentheses."""
    for m in _TO.finditer(text):
        before = text[: m.start()]
        if before.count("(") <= before.count(")"):
            return m
    return None


def split_item(text: str) -> Split:
    """Split free item text such as `Priya to send the quote by Friday`.

    Owner phrase = text before the first standalone `to` (kept verbatim), or an `@name`
    token. With neither, the whole text is the task and the owner phrase is None.
    """
    text = _collapse(text)
    owner: str | None
    if m := _AT_NAME.fullmatch(text):
        owner = "@" + m["name"]
        rest = m["rest"]
        if lead := _TO.match(rest):
            rest = rest[lead.end() :]
    elif m := _find_to(text):
        owner = text[: m.start()].strip() or None
        rest = text[m.end() :]
    elif m := _AT_TOKEN.search(text):
        owner = m.group()
        rest = f"{text[: m.start()]} {text[m.end() :]}"
    else:
        owner, rest = None, text
    task, due = split_due(rest)
    return Split(owner, task, due)
