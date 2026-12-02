"""Header extraction: markdown header block and YAML front matter, normalized to one shape."""

import re
from dataclasses import dataclass, field, replace

from actiontrack.domain import Person, make_person, person_key

_H1 = re.compile(r"#[ \t]+(.+?)\s*")
_MEETING_PREFIX = re.compile(r"meeting\s*:\s*", re.IGNORECASE)
_MD_FIELD = re.compile(r"\s*(date|attendees)\s*:\s*(.*?)\s*", re.IGNORECASE)
_YAML_KEY = re.compile(r"([A-Za-z_][\w -]*?)\s*:\s*(.*?)\s*")
_YAML_ITEM = re.compile(r"\s*-\s+(.*?)\s*")
_ATTENDEE_WITH_EMAIL = re.compile(r"([^<]*?)\s*<([^<>]*)>")
_EMAIL = re.compile(r"[^@\s<>]+@[^@\s<>]+")


@dataclass(frozen=True)
class RawHeader:
    title: str | None = None
    date_text: str | None = None
    # None when the field is absent; otherwise the raw comma-split entries.
    attendee_entries: tuple[str, ...] | None = None
    # Index into the line list where the body starts.
    body_start: int = 0
    warnings: tuple[str, ...] = field(default_factory=tuple)


def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1].strip()
    return value


def _split_entries(value: str) -> tuple[str, ...]:
    value = value.strip()
    if value.startswith("[") and value.endswith("]"):
        value = value[1:-1]
    return tuple(e for e in (_unquote(p) for p in value.split(",")) if e)


def _md_header(lines: list[str]) -> RawHeader:
    n = len(lines)
    i = 0
    while i < n and not lines[i].strip():
        i += 1

    title = None
    body_start = 0
    if i < n and (m := _H1.fullmatch(lines[i])):
        title = _MEETING_PREFIX.sub("", m[1], count=1).strip() or None
        i += 1
        body_start = i

    date_text = None
    attendees = None
    j = i
    while j < n:
        if not lines[j].strip():
            j += 1
            continue
        m = _MD_FIELD.fullmatch(lines[j])
        if not m:
            break
        key, value = m[1].lower(), m[2]
        if key == "date" and date_text is None:
            date_text = value or None
        elif key == "attendees" and attendees is None:
            attendees = _split_entries(value)
        j += 1
        body_start = j
    return RawHeader(title, date_text, attendees, body_start)


def _yaml_header(block: list[str], body_start: int) -> RawHeader:
    values: dict[str, str | list[str]] = {}
    list_key: str | None = None
    for raw in block:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if list_key and (m := _YAML_ITEM.fullmatch(raw)):
            items = values[list_key]
            assert isinstance(items, list)
            items.append(_unquote(m[1]))
            continue
        if m := _YAML_KEY.fullmatch(raw):
            key, value = m[1].strip().lower(), m[2]
            if value:
                values[key] = _unquote(value) if not value.startswith("[") else value
                list_key = None
            else:  # block list follows (or an empty value)
                values[key] = []
                list_key = key

    def scalar(key: str) -> str | None:
        v = values.get(key)
        return v or None if isinstance(v, str) else None

    attendees: tuple[str, ...] | None = None
    raw_att = values.get("attendees")
    if isinstance(raw_att, str):
        attendees = _split_entries(raw_att)
    elif isinstance(raw_att, list) and raw_att:
        attendees = tuple(e for e in raw_att if e)
    return RawHeader(scalar("title"), scalar("date"), attendees, body_start)


def extract_header(lines: list[str]) -> RawHeader:
    """Read the header of a note given as a list of lines (no line terminators)."""
    if lines and lines[0].strip() == "---":
        for j in range(1, len(lines)):
            if lines[j].strip() in ("---", "..."):
                return _yaml_header(lines[1:j], body_start=j + 1)
        header = _md_header(lines)
        warning = "front matter starting at line 1 is never closed; ignored"
        return replace(header, warnings=(*header.warnings, warning))
    return _md_header(lines)


def build_attendees(entries: tuple[str, ...]) -> tuple[tuple[Person, ...], list[str]]:
    """Turn raw entries (`Name` or `Name <email>`) into deduplicated Persons plus warnings."""
    warnings: list[str] = []
    people: dict[str, Person] = {}
    for entry in entries:
        email: str | None = None
        name = entry
        if m := _ATTENDEE_WITH_EMAIL.fullmatch(entry):
            name, email = m[1], m[2].strip()
        name = _unquote(" ".join(name.split()))
        if not name:
            warnings.append(f"ignored attendee entry without a name: {entry!r}")
            continue
        if email is not None and not _EMAIL.fullmatch(email):
            warnings.append(f"invalid email {email!r} for attendee {name!r}; ignored")
            email = None
        key = person_key(name)
        existing = people.get(key)
        if existing is None:
            people[key] = make_person(name, email)
        elif existing.email is None and email is not None:
            people[key] = make_person(existing.full_name, email)
    return tuple(people.values()), warnings
