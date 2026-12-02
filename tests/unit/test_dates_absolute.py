from datetime import date

import pytest

from actiontrack.dates import leading_weekday, parse_absolute_date


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("2026-09-01", date(2026, 9, 1)),
        ("9 September 2026", date(2026, 9, 9)),
        ("Monday, 14 September 2026", date(2026, 9, 14)),
        ("mon 14 sep 2026", date(2026, 9, 14)),
        ("September 9, 2026", date(2026, 9, 9)),
        ("3rd Oct 2026", date(2026, 10, 3)),
        ("  9   SEPTEMBER   2026 ", date(2026, 9, 9)),
    ],
)
def test_accepted_forms(text, expected):
    assert parse_absolute_date(text) == expected


@pytest.mark.parametrize(
    "text",
    [
        "",
        "sometime last week",
        "31 September 2026",
        "2026-13-01",
        "2026-02-30",
        "10 Sep",  # no year: not absolute
        "September 2026",
        "tomorrow",
        "9 September 2026 and more",
        "9 Smarch 2026",
        "Monday",
    ],
)
def test_rejected_forms(text):
    assert parse_absolute_date(text) is None


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Monday, 14 September 2026", 0),
        ("Sun 6 Sep 2026", 6),
        ("2026-09-01", None),
        ("9 September 2026", None),
    ],
)
def test_leading_weekday(text, expected):
    assert leading_weekday(text) == expected
