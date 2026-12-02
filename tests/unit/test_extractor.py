import pytest

from actiontrack.extractor import extract, extract_note, split_due, split_item
from actiontrack.parser import BodyLine, ParsedNote, parse, parse_bytes

HEADER = "# Meeting: T\nDate: 2026-09-16\nAttendees: A One\n\n"


def run(body: str):
    """Parse `body` under a standard header, then extract. Returns (items, warnings)."""
    note = parse_bytes((HEADER + body).encode(), "2026-09-16-t.md")
    assert isinstance(note, ParsedNote)
    result = extract_note(note)
    return list(result.items), list(result.warnings)


def one(body: str):
    items, warnings = run(body)
    assert len(items) == 1, items
    assert warnings == []
    return items[0]


def fields(item):
    return (item.owner_text, item.task_text, item.due_text)


# --- item forms --------------------------------------------------------------------------------


@pytest.mark.parametrize("bullet", ["-", "*", "+"])
def test_checkbox_bullets(bullet):
    item = one(f"{bullet} [ ] Priya to send the revised quote by Friday\n")
    assert fields(item) == ("Priya", "send the revised quote", "by Friday")
    assert item.checked is False
    assert item.marker_style == "bullet"
    assert item.nesting_level == 0
    assert item.source_file == "2026-09-16-t.md"


@pytest.mark.parametrize("mark", ["x", "X"])
def test_checked_either_case(mark):
    assert one(f"- [{mark}] Karan to revoke access\n").checked is True


def test_line_numbers_are_original_file_numbers():
    items, _ = run("intro\n\n- [ ] A to one\n- [ ] B to two\n")
    assert [i.line_no for i in items] == [7, 8]  # header is lines 1-3, blank line 4


def test_action_prefix():
    item = one("ACTION: Karan to circulate the offsite summary tomorrow\n")
    assert fields(item) == ("Karan", "circulate the offsite summary", "tomorrow")
    assert item.checked is False
    assert item.marker_style == "action-prefix"


def test_action_prefix_after_bullet_and_empty():
    assert one("- ACTION: Sam to ship it\n").owner_text == "Sam"
    items, warnings = run("ACTION:\n")
    assert items == [] and "empty task text" in warnings[0]


def test_lowercase_action_word_is_prose_not_an_item():
    assert run("Action: we should talk about it\n") == ([], [])


def test_table_row():
    item = one(
        "| Owner | Action | Due |\n|---|---|---|\n| Anita | Refresh the brand kit | 2026-10-09 |\n"
    )
    assert fields(item) == ("Anita", "Refresh the brand kit", "2026-10-09")
    assert item.marker_style == "table-row"
    assert item.checked is False


def test_table_columns_matched_by_name_in_any_order():
    body = (
        "| Due | Notes | Action | Owner |\n"
        "| :-- | --- | ---: | - |\n"
        "| by Friday | x | Ship it | Sam |\n"
    )
    assert fields(one(body)) == ("Sam", "Ship it", "by Friday")


def test_table_without_due_column_and_with_blank_cells():
    body = (
        "| Owner | Action |\n|---|---|\n| Sam | Ship it |\n| | Tidy up |\n"
        "|  |  |\n| Lena | Write docs |\n"
    )
    items, warnings = run(body)
    assert [fields(i) for i in items] == [
        ("Sam", "Ship it", None),
        (None, "Tidy up", None),
        ("Lena", "Write docs", None),
    ]
    assert warnings == []


def test_table_dash_due_is_no_due_and_empty_action_warns():
    body = "| Owner | Action | Due |\n|---|---|---|\n| Sam | Ship it | — |\n| Lena |  | Friday |\n"
    items, warnings = run(body)
    assert [fields(i) for i in items] == [("Sam", "Ship it", None)]
    assert len(warnings) == 1 and "table row" in warnings[0]


def test_table_without_owner_or_action_columns_is_not_items():
    assert run("| Name | Role |\n|---|---|\n| Sam | Dev |\n") == ([], [])
    assert run("| Owner | Notes |\n|---|---|\n| Sam | hello |\n") == ([], [])
    assert run("| Action | Notes |\n|---|---|\n| Ship | hello |\n") == ([], [])


def test_table_header_and_separator_rows_are_never_items():
    items, _ = run("| Owner | Action | Due |\n|-------|--------|-----|\n")
    assert items == []


def test_table_stops_at_first_non_table_line():
    body = (
        "| Owner | Action |\n|---|---|\n| Sam | Ship it |\n"
        "prose | with a pipe\n| Lena | not a row |\n"
    )
    assert [fields(i) for i in run(body)[0]] == [("Sam", "Ship it", None)]


def test_pipe_line_without_separator_is_not_a_table():
    assert run("| Owner | Action |\n| Sam | Ship it |\n") == ([], [])


# --- not items ---------------------------------------------------------------------------------


def test_plain_mentions_are_not_items():
    body = (
        "Rahul said an overview doc would help\n"
        "- Rahul to write an overview (no checkbox)\n"
        "Priya to send the slides\n"
        "[ ] floating checkbox without a bullet\n"
        "- []  empty brackets\n"
        "- [?] odd mark\n"
    )
    assert run(body) == ([], [])


def test_removed_regions_produce_no_items():
    body = (
        "> - [ ] Karan to refund customers by Friday\n"
        "```\n- [ ] Owner to remediate by <date>\n```\n"
        "<!-- - [ ] Sam to buy tokens by Friday -->\n"
        "- [ ] Sam to write the postmortem\n"
    )
    items, _ = run(body)
    assert [i.task_text for i in items] == ["write the postmortem"]


def test_items_found_without_an_action_items_heading_and_in_prose():
    body = "Long discussion here.\n\nMore talk.\n- [ ] Lena to follow up\nStill talking.\n"
    assert fields(one(body)) == ("Lena", "follow up", None)


def test_mixed_bullet_styles_in_one_list():
    items, _ = run("- [ ] A to one\n* [ ] B to two\n+ [x] C to three\nACTION: D to four\n")
    assert [i.owner_text for i in items] == ["A", "B", "C", "D"]


# --- nesting -----------------------------------------------------------------------------------


def test_nested_checkbox_is_its_own_item_with_level():
    items, _ = run(
        "- [ ] Meera to finalise targets by Oct 3rd\n  - [ ] Karan to validate targets by Oct 5th\n"
    )
    assert [(i.owner_text, i.nesting_level) for i in items] == [("Meera", 0), ("Karan", 1)]
    assert items[1].due_text == "by Oct 5th"


def test_nesting_levels_under_plain_bullets_tabs_and_resets():
    body = (
        "- Parent topic\n"
        "  - [ ] A to one\n"
        "    - [ ] B to two\n"
        "\t- [ ] C to three\n"  # tab = 4 spaces: same depth as B
        "  - [ ] D to four\n"
        "- [ ] E to five\n"
        "Some prose resets the list.\n"
        "  - [ ] F to six\n"
    )
    items, _ = run(body)
    assert [(i.owner_text, i.nesting_level) for i in items] == [
        ("A", 1), ("B", 2), ("C", 2), ("D", 1), ("E", 0), ("F", 0),
    ]  # fmt: skip


# --- owner phrase ------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "owner",
    ["Priya", "Priya N.", "Priya S.", "@anita", "Anita & Rahul", "Anita and Rahul",
     "Lena (with Priya)", "Everyone", "Team", "Someone", "TBD", "Priya Nair"],
)  # fmt: skip
def test_owner_phrases_preserved_verbatim(owner):
    assert split_item(f"{owner} to review the doc").owner_text == owner


def test_owner_is_text_before_first_standalone_to():
    s = split_item("Priya to send the quote to Acme by Friday")
    assert (s.owner_text, s.task_text) == ("Priya", "send the quote to Acme")
    # "to" inside a word is not standalone
    assert split_item("Tomas to tell Tony").owner_text == "Tomas"
    assert split_item("Stan to ship").owner_text == "Stan"


def test_to_inside_parentheses_does_not_split():
    s = split_item("Lena (with Priya to help) to collect feedback")
    assert s.owner_text == "Lena (with Priya to help)"
    assert s.task_text == "collect feedback"


def test_at_name_with_colon_and_optional_to():
    assert fields_s("@anita: audit colour contrast on the dashboard by Mon") == (
        "@anita", "audit colour contrast on the dashboard", "by Mon",
    )  # fmt: skip
    assert fields_s("@anita: to audit colour contrast") == ("@anita", "audit colour contrast", None)
    assert fields_s("@anita to audit colour contrast") == ("@anita", "audit colour contrast", None)


def fields_s(text):
    s = split_item(text)
    return (s.owner_text, s.task_text, s.due_text)


def test_at_name_token_without_to():
    assert fields_s("Fix the login bug @anita by Friday") == (
        "@anita",
        "Fix the login bug",
        "by Friday",
    )
    assert split_item("Email bob@example.com about it").owner_text is None


def test_no_to_and_no_at_means_empty_owner():
    assert fields_s("Update the style guide by Friday") == (
        None,
        "Update the style guide",
        "by Friday",
    )
    assert fields_s("to follow up with Acme") == (None, "follow up with Acme", None)


# --- due phrase --------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("text", "task", "due"),
    [
        ("Priya to send it by Friday", "send it", "by Friday"),
        ("Priya to send it before Friday", "send it", "before Friday"),
        ("Priya to send it until 2026-10-09", "send it", "until 2026-10-09"),
        ("Karan to freeze invoice edits from 9 Oct", "freeze invoice edits", "from 9 Oct"),
        (
            "Meera to demo the portal to Acme on 2026-10-14",
            "demo the portal to Acme",
            "on 2026-10-14",
        ),
        ("Anita to finalise copy by Wed 16 Sep", "finalise copy", "by Wed 16 Sep"),
        ("Meera to finalise targets by Oct 3rd", "finalise targets", "by Oct 3rd"),
        ("Priya to draft the plan by end of next week", "draft the plan", "by end of next week"),
        (
            "Priya to draft the plan by the end of the week",
            "draft the plan",
            "by the end of the week",
        ),
        ("Sam to write the postmortem by EOD tomorrow", "write the postmortem", "by EOD tomorrow"),
        ("Sam to propose rotation by mid-October", "propose rotation", "by mid-October"),
        ("Rahul to start spike by next Tuesday", "start spike", "by next Tuesday"),
        ("Priya to circulate it by EOD", "circulate it", "by EOD"),
        ("Priya to ship it by 31 Sep", "ship it", "by 31 Sep"),  # impossible date still a phrase
        (
            "Priya to ship it by November",
            "ship it",
            "by November",
        ),  # month alone: dates says unresolved
        ("Priya to ship it by next week", "ship it", "by next week"),
        ("Priya to ship it BY friday", "ship it", "BY friday"),
        ("Priya to ship it due 15 October", "ship it", "due 15 October"),
    ],
)
def test_due_phrase_after_marker(text, task, due):
    s = split_item(text)
    assert (s.task_text, s.due_text) == (task, due)


def test_due_phrase_inside_the_task_leaves_the_rest():
    assert fields_s("Rahul to patch the dependency by Monday for the release") == (
        "Rahul", "patch the dependency for the release", "by Monday",
    )  # fmt: skip


@pytest.mark.parametrize(
    ("text", "due"),
    [
        ("Priya to send it - by Friday", "by Friday"),
        ("Priya to send it — by Friday", "by Friday"),
        ("Priya to send it – by Friday", "by Friday"),
        ("Priya to send it, by Friday", "by Friday"),
        ("Priya to send it; by Friday", "by Friday"),
    ],
)
def test_separator_before_due_is_cleaned_from_task(text, due):
    s = split_item(text)
    assert (s.task_text, s.due_text) == ("send it", due)


def test_short_lead_in_stays_with_the_due_phrase():
    s = split_item("Lena to run the customer survey, results due 15 October")
    assert (s.task_text, s.due_text) == ("run the customer survey", "results due 15 October")
    s = split_item("Sam to cut cloud costs by 10% — proposal by 2026-10-09")
    assert (s.task_text, s.due_text) == ("cut cloud costs by 10%", "proposal by 2026-10-09")


def test_comma_before_by_does_not_swallow_the_previous_words():
    s = split_item("Karan to confirm scope, budget and owners by Friday")
    assert (s.task_text, s.due_text) == ("confirm scope, budget and owners", "by Friday")
    s = split_item("Karan to confirm scope, budget by Friday")
    assert (s.task_text, s.due_text) == ("confirm scope, budget", "by Friday")


@pytest.mark.parametrize(
    "text",
    [
        "Sam to cut cloud costs by 10%",
        "Sam to review 5 customer quotes",
        "Sam to review the first 50 invoices",
        "Sam to propose the on-call rotation",
        "Sam to enable MFA on all admin accounts",
        "Everyone to review the prototype before the next review",
        "Sam to book the room for Saturday 10 Oct",
        "Sam to schedule the QBR for November",
        "Sam to ship it by soon",
        "Sam to ship it by 5",
        "Sam to review it due diligence docs",
        "Sam to follow-on 10 Oct plans later",
        "Sam to fix it for tomorrow's call",
        "Sam to ask what we may do by-the-book",
    ],
)
def test_non_dates_stay_in_the_task(text):
    s = split_item(text)
    assert s.due_text is None
    assert s.task_text == text.split(" to ", 1)[1]


def test_may_is_a_month_only_with_a_day_number():
    assert split_item("Sam to ship by May 5").due_text == "by May 5"
    assert split_item("Sam to ship by 5 May").due_text == "by 5 May"
    assert split_item("Sam to ship by may").due_text is None
    assert split_item("Sam to say we may ship by Friday").due_text == "by Friday"


def test_first_valid_marker_wins():
    s = split_item("Sam to ship by 10% growth by Friday or by Monday")
    assert s.due_text == "by Friday"


def test_trailing_bare_date():
    assert fields_s("Priya to send slides 2026-09-21") == ("Priya", "send slides", "2026-09-21")
    assert fields_s("Priya to send slides 21 Sep") == ("Priya", "send slides", "21 Sep")
    assert fields_s("Priya to send slides Oct 3rd.") == ("Priya", "send slides", "Oct 3rd")
    assert fields_s("Priya to send slides tomorrow") == ("Priya", "send slides", "tomorrow")
    assert fields_s("Priya to send slides today") == ("Priya", "send slides", "today")
    # a bare date that is not trailing, or follows "for", is part of the task
    assert split_item("Priya to prepare 21 Sep notes").due_text is None
    assert split_item("Priya to plan for 21 Sep").due_text is None
    assert split_item("Priya to plan the offsite in 21 Sep").due_text is None


def test_split_due_keeps_marker_and_only_cleans_ends():
    assert split_due("  send   the quote ,  by  Friday ") == ("send the quote", "by Friday")
    assert split_due("") == ("", None)


# --- empty task and edge cases -----------------------------------------------------------------


def test_empty_checkbox_task_is_skipped_with_warning():
    items, warnings = run("- [ ]\n- [x]   \n- [ ] Sam to ship it\n")
    assert [i.owner_text for i in items] == ["Sam"]
    assert warnings == [
        "line 5: checkbox with empty task text; skipped",
        "line 6: checkbox with empty task text; skipped",
    ]


def test_owner_with_nothing_after_to_is_skipped_with_warning():
    items, warnings = run("- [ ] Priya to\n- [ ] Lena to by Friday\n")
    assert items == []
    assert len(warnings) == 2


def test_owner_only_after_to_with_due_only_is_skipped():
    items, warnings = run("- [ ] Priya to by Friday\n")
    assert items == [] and "empty task text" in warnings[0]


def test_whitespace_is_collapsed_and_crlf_handled():
    note = parse_bytes(
        b"# Meeting: T\r\nDate: 2026-09-16\r\n\r\n"
        b"-   [ ]   Priya   to   send   it   by   Friday\r\n",
        "2026-09-16-t.md",
    )
    (item,) = extract_note(note).items
    assert fields(item) == ("Priya", "send it", "by Friday")


def test_extract_accepts_plain_bodylines_and_is_deterministic():
    body = [BodyLine(3, "- [ ] Sam to ship it by Friday"), BodyLine(5, "")]
    first = extract(body, "a.md")
    assert first == extract(iter(body), "a.md")
    assert first.items[0].line_no == 3 and first.items[0].source_file == "a.md"


def test_extract_empty_body():
    result = extract([], "a.md")
    assert result.items == () and result.warnings == ()


def test_table_not_adjacent_lines_is_not_a_table():
    # a removed line (e.g. a blockquote) between header and separator breaks the table
    body = [
        BodyLine(1, "| Owner | Action |"),
        BodyLine(3, "|---|---|"),
        BodyLine(4, "| Sam | Ship it |"),
    ]
    assert extract(body, "a.md").items == ()


# --- real sample notes -------------------------------------------------------------------------


def sample_items(sample_notes_dir, name):
    note = parse(sample_notes_dir / name)
    assert isinstance(note, ParsedNote)
    return list(extract_note(note).items)


def test_sample_exclusions_yield_only_the_real_actions(sample_notes_dir):
    incident = sample_items(sample_notes_dir, "2026-09-21-incident-review.md")
    assert [i.owner_text for i in incident] == ["Sam", "Rahul", "Priya", "Karan"]
    assert incident[3].due_text is None  # the quoted "by Friday" version is gone

    security = sample_items(sample_notes_dir, "2026-10-09-security-review.md")
    assert [i.owner_text for i in security] == ["Sam", "Rahul", "Priya", "Karan"]
    assert [i.checked for i in security] == [False, False, False, True]


def test_sample_offsite_has_every_form(sample_notes_dir):
    items = sample_items(sample_notes_dir, "2026-09-30-q4-offsite.md")
    styles = {i.marker_style for i in items}
    assert styles == {"bullet", "table-row", "action-prefix"}
    by_owner = {i.owner_text: i for i in items}
    assert any(i.owner_text == "Karan" and i.nesting_level == 1 for i in items)
    assert by_owner["Anita"].task_text == "Refresh the brand kit"
    survey = next(i for i in items if i.owner_text == "Lena")
    assert survey.due_text == "results due 15 October"


def test_sample_finance_sync_percent_is_not_a_date(sample_notes_dir):
    items = sample_items(sample_notes_dir, "2026-10-02-finance-sync.md")
    cost = next(i for i in items if "cloud costs" in i.task_text)
    assert cost.task_text == "cut cloud costs by 10%"
    assert cost.due_text == "proposal by 2026-10-09"


def test_sample_malformed_notes_are_not_parsed_so_yield_nothing(sample_notes_dir):
    assert not isinstance(parse(sample_notes_dir / "untitled.md"), ParsedNote)


def test_every_sample_item_has_an_owner_or_is_explainable(sample_notes_dir):
    total = 0
    for path in sorted(sample_notes_dir.glob("*.md")):
        note = parse(path)
        if not isinstance(note, ParsedNote):
            continue
        result = extract_note(note)
        assert result.warnings == (), path.name
        for item in result.items:
            total += 1
            assert item.task_text.strip() == item.task_text and item.task_text
            assert item.line_no >= 1
    assert total > 100
