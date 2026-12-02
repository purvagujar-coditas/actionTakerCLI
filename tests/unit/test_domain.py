import dataclasses
from datetime import date, datetime

import pytest

from actiontrack.domain import (
    UNASSIGNED,
    FileResult,
    IngestRun,
    Item,
    Note,
    RawItem,
    ambiguous_owner,
    assign_ids,
    group_owner,
    is_ambiguous_owner,
    is_group_owner,
    is_special_owner,
    item_id,
    make_person,
    normalized_task,
    person_key,
)

# --- person_key / person -----------------------------------------------------------------------


def test_person_key_lowercases_and_collapses_whitespace():
    assert person_key("  Priya   NAIR ") == "priya nair"


def test_person_key_ignores_email():
    assert make_person("Priya Nair").person_key == make_person("Priya Nair", "p@x.com").person_key


def test_make_person_rejects_blank():
    with pytest.raises(ValueError):
        make_person("   ")


# --- special owners ----------------------------------------------------------------------------


def test_special_owners():
    assert UNASSIGNED == "unassigned"
    assert group_owner("Everyone") == "group:everyone"
    assert ambiguous_owner("Priya") == "ambiguous:priya"
    assert is_group_owner("group:team") and not is_group_owner("priya nair")
    assert is_ambiguous_owner("ambiguous:rahul") and not is_ambiguous_owner("group:team")
    assert all(is_special_owner(o) for o in ("unassigned", "group:all", "ambiguous:priya"))
    assert not is_special_owner("priya nair")


# --- normalized_task ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Draft the case study outline", "draft the case study outline"),
        ("to draft the case study outline", "draft the case study outline"),
        ("The pipeline sheet update.", "pipeline sheet update"),
        ("A new deck", "new deck"),
        ("an overview", "overview"),
        ("to the report", "report"),
        ("a to do list", "to do list"),  # article is not a leading "to"
        ("  Update   the\tsheet!! ", "update the sheet"),
        ("Fix: login, logout & reset", "fix login logout reset"),
        ("Don't forget it", "dont forget it"),
        ("Don’t forget it", "dont forget it"),
        ("end-to-end tests", "end to end tests"),
        ("Pay Zoë’s invoice", "pay zoës invoice"),
        ("", ""),
        ("to", ""),
    ],
)
def test_normalized_task(raw, expected):
    assert normalized_task(raw) == expected


def test_normalized_task_removes_owner_and_due_phrases():
    assert (
        normalized_task("Lena to draft the outline by Friday", remove=["Lena", "by friday"])
        == "draft the outline"
    )
    assert normalized_task("Chase Orbit Labs by Fri", remove=["by Fri", ""]) == "chase orbit labs"


# --- item_id -----------------------------------------------------------------------------------


def test_item_id_is_8_hex_and_deterministic():
    a = item_id("priya nair", "Update the pipeline sheet")
    assert a == item_id("priya nair", "update the pipeline sheet.")
    assert len(a) == 8 and int(a, 16) >= 0


def test_same_task_for_different_owners_gives_different_ids():
    assert item_id("priya nair", "send slides") != item_id("rahul mehta", "send slides")


def test_normalization_differences_do_not_change_id():
    assert item_id("sam okafor", "to write the postmortem") == item_id(
        "sam okafor", "Write the postmortem!"
    )


def test_different_tasks_give_different_ids():
    assert item_id("sam okafor", "write the postmortem") != item_id(
        "sam okafor", "review the postmortem"
    )


def test_item_id_length_parameter():
    assert item_id("a", "b", 12).startswith(item_id("a", "b", 8))
    with pytest.raises(ValueError):
        item_id("a", "b", 0)
    with pytest.raises(ValueError):
        item_id("a", "b", 65)


def test_due_date_status_and_source_never_affect_id():
    base = Item(id="x", owner_key="sam okafor", owner_label="Sam", task="write the postmortem")
    changed = dataclasses.replace(
        base,
        due_date=date(2026, 9, 22),
        status_recorded="done",
        completed_via="cli",
        completed_at=date(2026, 9, 23),
    )
    assert item_id(base.owner_key, base.task) == item_id(changed.owner_key, changed.task)


# --- assign_ids --------------------------------------------------------------------------------


def test_assign_ids_matches_item_id_when_no_collision():
    pairs = [("sam okafor", "write the postmortem"), ("rahul mehta", "patch express")]
    ids = assign_ids(pairs)
    assert ids == {p: item_id(*p) for p in pairs}


def test_assign_ids_extends_both_colliding_ids_to_12(monkeypatch):
    import actiontrack.domain.identity as identity

    real = identity.hashlib.sha256

    class Forced:
        """Force identical 8-char prefixes for two specific tasks, distinct beyond that."""

        def __init__(self, data):
            text = data.decode()
            self._h = real(data)
            self._forced = None
            if text.endswith("|task a"):
                self._forced = "deadbeef" + "0" * 8 + "a" * 48
            elif text.endswith("|task b"):
                self._forced = "deadbeef" + "1" * 8 + "b" * 48

        def hexdigest(self):
            return self._forced or self._h.hexdigest()

    monkeypatch.setattr(identity.hashlib, "sha256", Forced)
    ids = assign_ids([("o", "task a"), ("o", "task b"), ("o", "task c")])
    assert ids[("o", "task a")] == "deadbeef0000"
    assert ids[("o", "task b")] == "deadbeef1111"
    assert len(ids[("o", "task c")]) == 8  # unrelated item keeps 8


def test_assign_ids_same_identity_shares_id_and_dedupes_input():
    ids = assign_ids([("o", "To send slides"), ("o", "the send slides"), ("o", "To send slides")])
    assert len(ids) == 2
    assert ids[("o", "To send slides")] == ids[("o", "the send slides")]


# --- value objects -----------------------------------------------------------------------------


def test_objects_are_frozen():
    p = make_person("A One")
    with pytest.raises(dataclasses.FrozenInstanceError):
        p.label = "A"  # type: ignore[misc]
    item = Item(id="x", owner_key="o", owner_label="O", task="t")
    with pytest.raises(dataclasses.FrozenInstanceError):
        item.task = "u"  # type: ignore[misc]


def test_item_validation():
    with pytest.raises(ValueError):
        Item(id="x", owner_key="o", owner_label="O", task="t", status_recorded="overdue")
    with pytest.raises(ValueError):
        Item(id="x", owner_key="o", owner_label="O", task="t", flags=frozenset({"nope"}))
    with pytest.raises(ValueError):
        Item(id="x", owner_key="o", owner_label="O", task="t", completed_via="cli")
    ok = Item(
        id="x",
        owner_key="o",
        owner_label="O",
        task="t",
        status_recorded="done",
        completed_via="note",
        flags=frozenset({"no_date"}),
    )
    assert ok.status_recorded == "done"


def test_raw_item_and_note_validation():
    RawItem("a.md", 3, False, "Sam", "chase", "Friday", "bullet")
    with pytest.raises(ValueError):
        RawItem("a.md", 3, False, None, "x", None, "numbered")
    with pytest.raises(ValueError):
        RawItem("a.md", 3, False, None, "x", None, "bullet", nesting_level=-1)
    Note("a.md", date(2026, 9, 1), "header")
    with pytest.raises(ValueError):
        Note("a.md", date(2026, 9, 1), "guess")
    assert Note("a.md", None, "filename").raw_items == ()


def test_ingest_run_and_file_result():
    run = IngestRun("r1", datetime(2026, 12, 2, 9, 0), "notes/notes")
    assert run.counters.parsed == 0 and run.files == ()
    with pytest.raises(ValueError):
        FileResult("a.md", "weird")
