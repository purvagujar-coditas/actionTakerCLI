"""actiontrack.status: effective item status. Never reads the system clock. See SPEC.md.

"Overdue" is defined here and nowhere else. It is derived at read time from the recorded
status, the due date and a `today` supplied by the caller; it is never stored.
"""

from datetime import date

from actiontrack.domain import Item
from actiontrack.domain.models import STATUS_DONE

EFFECTIVE_OPEN = "open"
EFFECTIVE_DONE = "done"
EFFECTIVE_OVERDUE = "overdue"


def days_overdue(item: Item, today: date) -> int | None:
    """Whole days past the due date, for overdue items only; None otherwise."""
    if item.status_recorded == STATUS_DONE or item.due_date is None or item.due_date >= today:
        return None
    return (today - item.due_date).days


def effective_status(item: Item, today: date) -> str:
    """`done`, `overdue` or `open` for `item` as of `today` (done wins over due date)."""
    if item.status_recorded == STATUS_DONE:
        return EFFECTIVE_DONE
    if days_overdue(item, today) is not None:
        return EFFECTIVE_OVERDUE
    return EFFECTIVE_OPEN


__all__ = [
    "EFFECTIVE_DONE",
    "EFFECTIVE_OPEN",
    "EFFECTIVE_OVERDUE",
    "days_overdue",
    "effective_status",
]
