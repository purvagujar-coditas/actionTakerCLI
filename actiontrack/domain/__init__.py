"""actiontrack.domain: plain shared data objects. No I/O. See SPEC.md in this folder.

Only the pieces needed so far are implemented (Person, person_key). Note, RawItem, Item and
IngestRun are still to come (domain/task-list.md T2.1).
"""

from dataclasses import dataclass


def person_key(full_name: str) -> str:
    """Identity of a person: full name, lowercased, whitespace collapsed (domain/SPEC.md)."""
    return " ".join(full_name.lower().split())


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


__all__ = ["Person", "make_person", "person_key"]
