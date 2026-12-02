import dataclasses
from datetime import date
from pathlib import Path

import pytest

from actiontrack.domain import Item
from actiontrack.status import (
    EFFECTIVE_DONE,
    EFFECTIVE_OPEN,
    EFFECTIVE_OVERDUE,
    days_overdue,
    effective_status,
)

TODAY = date(2026, 12, 2)


def item(due=None, status="open"):
    via = "cli" if status == "done" else None
    return Item(
        id="x", owner_key="o", owner_label="O", task="t",
        due_date=due, status_recorded=status, completed_via=via,
    )  # fmt: skip


def test_open_with_past_due_date_is_overdue():
    i = item(date(2026, 10, 16))
    assert effective_status(i, TODAY) == EFFECTIVE_OVERDUE
    assert days_overdue(i, TODAY) == 47


def test_due_yesterday_is_overdue_by_one_day():
    i = item(date(2026, 12, 1))
    assert effective_status(i, TODAY) == EFFECTIVE_OVERDUE
    assert days_overdue(i, TODAY) == 1


def test_due_today_is_open_not_late():
    i = item(TODAY)
    assert effective_status(i, TODAY) == EFFECTIVE_OPEN
    assert days_overdue(i, TODAY) is None


def test_due_in_future_is_open():
    i = item(date(2026, 12, 3))
    assert effective_status(i, TODAY) == EFFECTIVE_OPEN
    assert days_overdue(i, TODAY) is None


def test_no_date_is_never_overdue():
    i = item(None)
    assert effective_status(i, TODAY) == EFFECTIVE_OPEN
    assert effective_status(i, date(2099, 1, 1)) == EFFECTIVE_OPEN
    assert days_overdue(i, date(2099, 1, 1)) is None


@pytest.mark.parametrize("due", [None, date(2026, 1, 1), TODAY, date(2027, 1, 1)])
def test_done_wins_regardless_of_due_date(due):
    i = item(due, status="done")
    assert effective_status(i, TODAY) == EFFECTIVE_DONE
    assert days_overdue(i, TODAY) is None


def test_result_depends_only_on_arguments_and_is_never_stored():
    i = item(date(2026, 12, 1))
    before = dataclasses.asdict(i)
    assert effective_status(i, TODAY) == EFFECTIVE_OVERDUE
    assert effective_status(i, date(2026, 11, 30)) == EFFECTIVE_OPEN  # same item, earlier today
    assert dataclasses.asdict(i) == before
    assert "overdue" not in before.values()


def test_status_module_never_reads_the_system_clock():
    source = Path(__file__).resolve().parents[2] / "actiontrack" / "status" / "__init__.py"
    text = source.read_text(encoding="utf-8")
    for needle in ("today()", "now(", "utcnow", "import time", "from time", "time.time"):
        assert needle not in text
