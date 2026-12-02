"""Frozen value objects shared by every module. No I/O."""

from dataclasses import dataclass, field
from datetime import date, datetime

from actiontrack.domain.identity import person_key

DATE_FROM_HEADER = "header"
DATE_FROM_FILENAME = "filename"
DATE_SOURCES = frozenset({DATE_FROM_HEADER, DATE_FROM_FILENAME})

MARKER_STYLES = frozenset({"bullet", "action-prefix", "table-row"})

STATUS_OPEN = "open"
STATUS_DONE = "done"
STATUSES = frozenset({STATUS_OPEN, STATUS_DONE})

COMPLETED_VIA_NOTE = "note"
COMPLETED_VIA_CLI = "cli"
COMPLETED_VIA = frozenset({COMPLETED_VIA_NOTE, COMPLETED_VIA_CLI})

FLAGS = frozenset(
    {
        "no_owner",
        "ambiguous_owner",
        "group_owner",
        "no_date",
        "unresolved_date",
        "date_from_filename",
    }
)


def _check_member(name: str, value: object, allowed: frozenset[str]) -> None:
    if value not in allowed:
        raise ValueError(f"invalid {name} {value!r}; expected one of {sorted(allowed)}")


@dataclass(frozen=True)
class Person:
    person_key: str
    full_name: str
    first_name: str
    # Assigned by the people registry (people/SPEC.md); None until then.
    label: str | None = None
    # May be None until the people directory supplies it.
    email: str | None = None


def make_person(full_name: str, email: str | None = None) -> Person:
    """Build a Person from a display name, collapsing whitespace. `full_name` must be non-blank."""
    name = " ".join(full_name.split())
    if not name:
        raise ValueError("person name is blank")
    return Person(
        person_key=person_key(name),
        full_name=name,
        first_name=name.split(" ")[0],
        email=email,
    )


@dataclass(frozen=True)
class RawItem:
    """Extractor output, before owner and date resolution."""

    source_file: str
    line_no: int
    checked: bool
    owner_text: str | None
    task_text: str
    due_text: str | None
    marker_style: str  # bullet | action-prefix | table-row
    nesting_level: int = 0

    def __post_init__(self) -> None:
        _check_member("marker_style", self.marker_style, MARKER_STYLES)
        if self.nesting_level < 0:
            raise ValueError("nesting_level must be >= 0")


@dataclass(frozen=True)
class Note:
    source_file: str
    meeting_date: date | None
    date_source: str  # header | filename
    title: str | None = None
    attendees: tuple[Person, ...] = ()
    raw_items: tuple[RawItem, ...] = ()
    warnings: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        _check_member("date_source", self.date_source, DATE_SOURCES)


@dataclass(frozen=True)
class Source:
    """Where an item was seen."""

    file: str
    line: int
    meeting_date: date


@dataclass(frozen=True)
class Item:
    """A stored action item. Overdue is derived at read time and never stored."""

    id: str
    owner_key: str
    owner_label: str
    task: str
    due_date: date | None = None
    due_text: str | None = None
    status_recorded: str = STATUS_OPEN
    completed_via: str | None = None
    completed_at: date | None = None
    sources: tuple[Source, ...] = ()
    collaborators: tuple[str, ...] = ()  # person_keys
    flags: frozenset[str] = frozenset()
    first_seen: date | None = None
    last_seen: date | None = None

    def __post_init__(self) -> None:
        _check_member("status_recorded", self.status_recorded, STATUSES)
        if self.completed_via is not None:
            _check_member("completed_via", self.completed_via, COMPLETED_VIA)
        unknown = set(self.flags) - FLAGS
        if unknown:
            raise ValueError(f"unknown flags {sorted(unknown)}")
        if self.status_recorded == STATUS_OPEN and self.completed_via is not None:
            raise ValueError("an open item cannot have completed_via")


@dataclass(frozen=True)
class RunCounters:
    """Counters for one ingest run (report/SPEC.md)."""

    files_seen: int = 0
    md_files: int = 0
    ignored: int = 0
    parsed: int = 0
    malformed: int = 0
    raw_items: int = 0
    inserted: int = 0
    updated: int = 0
    unchanged: int = 0
    merged: int = 0
    fuzzy_merged: int = 0


@dataclass(frozen=True)
class FileResult:
    file: str
    result: str  # parsed | malformed | ignored
    items_found: int = 0
    warnings: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        _check_member("result", self.result, frozenset({"parsed", "malformed", "ignored"}))


@dataclass(frozen=True)
class IngestRun:
    run_id: str
    started_at: datetime
    folder: str
    counters: RunCounters = field(default_factory=RunCounters)
    files: tuple[FileResult, ...] = ()
