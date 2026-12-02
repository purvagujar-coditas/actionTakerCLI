from datetime import date
from pathlib import Path

import pytest

from actiontrack.dates import (
    STATUS_NONE,
    STATUS_RESOLVED,
    STATUS_UNRESOLVED,
    Resolution,
    resolve,
)

# 2026-09-16 is a Wednesday. Week: Mon 14, Tue 15, Wed 16, Thu 17, Fri 18, Sat 19, Sun 20.
WED = date(2026, 9, 16)


def r(text, meeting=WED):
    return resolve(text, meeting)


def d(text, meeting=WED):
    res = r(text, meeting)
    assert res.status == STATUS_RESOLVED, (text, res)
    return res.date


# --- every sample phrase from dates/SPEC.md ----------------------------------------------------
# (phrase, meeting date, expected)
SAMPLES = [
    ("by Friday", WED, date(2026, 9, 18)),
    ("by Wed", WED, date(2026, 9, 23)),  # strictly after the meeting day
    ("by Thursday", WED, date(2026, 9, 17)),
    ("by tomorrow", WED, date(2026, 9, 17)),
    ("by 2026-09-08", WED, date(2026, 9, 8)),
    ("by 10 Sep", WED, date(2026, 9, 10)),
    ("by end of next week", WED, date(2026, 9, 25)),
    ("by end of month", WED, date(2026, 9, 30)),
    ("by Oct 3rd", WED, date(2026, 10, 3)),
    ("results due 15 October", WED, date(2026, 10, 15)),
    ("by mid-October", WED, date(2026, 10, 15)),
    ("by EOD", WED, WED),
    ("by EOD tomorrow", WED, date(2026, 9, 17)),
    ("by Monday", WED, date(2026, 9, 21)),
    ("by next Tuesday", WED, date(2026, 9, 22)),
    ("from 9 Oct", WED, date(2026, 10, 9)),
    ("on 2026-10-14", WED, date(2026, 10, 14)),
    ("by 23 Oct", WED, date(2026, 10, 23)),
    ("by 12 Oct", WED, date(2026, 10, 12)),
    ("by Wed 16 Sep", WED, date(2026, 9, 16)),
]


@pytest.mark.parametrize(("text", "meeting", "expected"), SAMPLES)
def test_spec_sample_phrases(text, meeting, expected):
    assert r(text, meeting) == Resolution(expected, STATUS_RESOLVED)


# --- convention table --------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Saturday 10 Oct", date(2026, 10, 10)),
        ("Wed 16 Sep", date(2026, 9, 16)),  # explicit date wins over weekday
        ("Mon 17 Sep", date(2026, 9, 17)),  # even a mismatching weekday
        ("Oct 3", date(2026, 10, 3)),
        ("October 3rd, 2027", date(2027, 10, 3)),
        ("15 October 2026", date(2026, 10, 15)),
        ("2026-9-8", date(2026, 9, 8)),
        ("today", WED),
        ("eod", WED),
        ("tomorrow", date(2026, 9, 17)),
        ("end of week", date(2026, 9, 18)),
        ("end of the week", date(2026, 9, 18)),
        ("end of next week", date(2026, 9, 25)),
        ("end of month", date(2026, 9, 30)),
        ("mid October", date(2026, 10, 15)),
        ("mid-october", date(2026, 10, 15)),
        ("midoctober", date(2026, 10, 15)),
        ("friday", date(2026, 9, 18)),
        ("fri", date(2026, 9, 18)),
        ("next friday", date(2026, 9, 25)),
        ("next Mon", date(2026, 9, 21)),
        ("this Thursday", date(2026, 9, 17)),
    ],
)
def test_conventions(text, expected):
    assert d(text) == expected


@pytest.mark.parametrize("marker", ["by", "before", "due", "until", "on", "from", "BY", ""])
def test_marker_words_ignored(marker):
    assert d(f"{marker} 10 Sep".strip()) == date(2026, 9, 10)


def test_case_commas_and_ordinals_ignored():
    assert d("BY OCT 3RD,") == date(2026, 10, 3)
    assert d("  by   1st  oct") == date(2026, 10, 1)
    assert d("Friday, 18 September") == date(2026, 9, 18)


# --- weekday arithmetic (Monday to Sunday weeks) -----------------------------------------------


@pytest.mark.parametrize(
    ("meeting", "text", "expected"),
    [
        (date(2026, 9, 14), "friday", date(2026, 9, 18)),  # Monday meeting
        (date(2026, 9, 14), "monday", date(2026, 9, 21)),  # same weekday -> next week
        (date(2026, 9, 14), "next tuesday", date(2026, 9, 22)),  # following calendar week
        (date(2026, 9, 20), "next tuesday", date(2026, 9, 22)),  # Sunday meeting
        (date(2026, 9, 20), "tuesday", date(2026, 9, 22)),
        (date(2026, 9, 18), "end of week", date(2026, 9, 18)),  # Friday meeting
        (date(2026, 9, 19), "end of week", date(2026, 9, 19)),  # Saturday: meeting date
        (date(2026, 9, 20), "end of week", date(2026, 9, 20)),  # Sunday: meeting date
        (date(2026, 9, 20), "end of next week", date(2026, 9, 25)),
        (date(2026, 9, 14), "end of next week", date(2026, 9, 25)),
        (date(2026, 12, 30), "end of next week", date(2027, 1, 8)),  # year boundary
        (date(2026, 12, 30), "tomorrow", date(2026, 12, 31)),
        (date(2026, 12, 31), "tomorrow", date(2027, 1, 1)),
        (date(2024, 2, 28), "tomorrow", date(2024, 2, 29)),  # leap day
        (date(2024, 2, 10), "end of month", date(2024, 2, 29)),
        (date(2026, 2, 10), "end of month", date(2026, 2, 28)),
        (date(2026, 12, 1), "end of month", date(2026, 12, 31)),
    ],
)
def test_weekday_and_relative_arithmetic(meeting, text, expected):
    assert d(text, meeting) == expected


# --- year inference ----------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("meeting", "text", "expected"),
    [
        (date(2026, 10, 14), "10 Mar", date(2027, 3, 10)),  # 7 months back -> next year
        (date(2026, 10, 14), "10 Apr", date(2027, 4, 10)),  # more than 6 months back
        (date(2026, 10, 14), "14 Apr", date(2026, 4, 14)),  # exactly 6 months back: this year
        (date(2026, 10, 14), "15 Apr", date(2026, 4, 15)),  # under 6 months back: this year
        (date(2026, 10, 14), "9 Oct", date(2026, 10, 9)),  # a few days back: this year
        (date(2026, 12, 20), "10 Jan", date(2027, 1, 10)),  # cutoff is 20 Jun: rolls over
        (date(2026, 12, 20), "5 Jan", date(2027, 1, 5)),
        (date(2026, 12, 20), "25 Jun", date(2026, 6, 25)),  # after the cutoff: this year
        (date(2026, 9, 3), "10 Dec", date(2026, 12, 10)),  # future stays this year
        (date(2026, 9, 3), "mid-March", date(2026, 3, 15)),  # cutoff is 3 Mar: still this year
        (date(2026, 9, 3), "mid-February", date(2027, 2, 15)),  # before the cutoff: rolls over
        (date(2026, 9, 3), "mid-November", date(2026, 11, 15)),
        (date(2026, 9, 3), "1 Jan 2025", date(2025, 1, 1)),  # explicit year is honoured
    ],
)
def test_year_inference(meeting, text, expected):
    assert r(text, meeting) == Resolution(expected, STATUS_RESOLVED)


# --- none / unresolved -------------------------------------------------------------------------


@pytest.mark.parametrize("text", [None, "", "   ", "\n\t"])
def test_no_phrase_is_none(text):
    assert r(text) == Resolution(None, STATUS_NONE)


@pytest.mark.parametrize(
    "text",
    [
        "soon",
        "ASAP",
        "sometime next quarter",
        "next week",
        "end of next month",
        "when the vendor replies",
        "by 5",
        "31 Sep",  # impossible date
        "30 Feb",
        "2026-02-30",
        "2026-13-01",
        "Sep 31",
        "November",  # month alone is not a deadline
        "by Oct",
        "mid-Smarch",
    ],
)
def test_unresolved(text):
    assert r(text) == Resolution(None, STATUS_UNRESOLVED)


def test_feb_29_in_non_leap_year_is_unresolved():
    assert r("29 Feb", date(2026, 9, 1)).status == STATUS_UNRESOLVED
    assert d("29 Feb", date(2028, 1, 10)) == date(2028, 2, 29)


def test_first_expression_wins():
    assert d("by Friday or 10 Oct") == date(2026, 9, 18)
    assert d("10 Oct, otherwise Friday") == date(2026, 10, 10)
    assert d("EOD tomorrow") == date(2026, 9, 17)  # one expression, not "EOD" then "tomorrow"
    assert r("November or 10 Oct").status == STATUS_UNRESOLVED  # first is month-only


def test_may_as_a_verb_is_not_a_month():
    assert d("we may ship by Friday") == date(2026, 9, 18)
    assert d("5 May", date(2026, 3, 1)) == date(2026, 5, 5)
    assert d("May 5", date(2026, 3, 1)) == date(2026, 5, 5)


def test_word_boundaries():
    # "sat" / "sun" / "mon" must not match inside other words
    assert r("saturate the sunshine monitor").status == STATUS_UNRESOLVED
    assert r("decide by someday").status == STATUS_UNRESOLVED


# --- meeting date source / purity --------------------------------------------------------------


def test_relative_phrases_use_the_meeting_date_given_whatever_its_source():
    # date_from_filename notes pass the file-name date; relative phrases resolve against it
    assert d("by Friday", date(2026, 10, 3)) == date(2026, 10, 9)  # Sat 3 Oct -> Fri 9 Oct
    assert d("by 15 Oct", date(2026, 10, 3)) == date(2026, 10, 15)


def test_resolution_is_deterministic_and_immutable():
    assert r("by Friday") == r("by Friday")
    with pytest.raises(AttributeError):
        r("by Friday").status = "x"  # type: ignore[misc]


def test_dates_package_never_reads_the_system_clock():
    package = Path(__file__).resolve().parents[2] / "actiontrack" / "dates"
    forbidden = ("today()", "now(", "utcnow", "import time", "from time", "time.time", "monotonic")
    for source in package.glob("*.py"):
        text = source.read_text(encoding="utf-8")
        for needle in forbidden:
            assert needle not in text, f"{source.name} contains {needle!r}"
