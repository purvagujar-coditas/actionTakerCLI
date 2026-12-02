"""actiontrack.domain: plain shared data objects and identity rules. No I/O. See SPEC.md."""

from actiontrack.domain.identity import (
    UNASSIGNED,
    ambiguous_owner,
    assign_ids,
    group_owner,
    is_ambiguous_owner,
    is_group_owner,
    is_special_owner,
    item_id,
    normalized_task,
    person_key,
)
from actiontrack.domain.models import (
    FLAGS,
    FileResult,
    IngestRun,
    Item,
    Note,
    Person,
    RawItem,
    RunCounters,
    Source,
    make_person,
)

__all__ = [
    "FLAGS",
    "UNASSIGNED",
    "FileResult",
    "IngestRun",
    "Item",
    "Note",
    "Person",
    "RawItem",
    "RunCounters",
    "Source",
    "ambiguous_owner",
    "assign_ids",
    "group_owner",
    "is_ambiguous_owner",
    "is_group_owner",
    "is_special_owner",
    "item_id",
    "make_person",
    "normalized_task",
    "person_key",
]
