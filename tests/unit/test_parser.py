from datetime import date

import pytest

from actiontrack.parser import (
    DATE_FROM_FILENAME,
    DATE_FROM_HEADER,
    Malformed,
    ParsedNote,
    parse,
    parse_bytes,
)

# --- helpers -----------------------------------------------------------------------------------


def ok(result) -> ParsedNote:
    assert isinstance(result, ParsedNote), result
    return result


def names(note: ParsedNote) -> list[str]:
    return [p.full_name for p in note.attendees]


def text_lines(note: ParsedNote) -> list[tuple[int, str]]:
    """Non-blank surviving body lines as (line_no, text)."""
    return [(b.line_no, b.text) for b in note.body if b.text.strip()]


def pb(text: str, name: str = "2026-01-01-x.md"):
    return parse_bytes(text.encode("utf-8"), name)


# --- header styles -----------------------------------------------------------------------------


def test_markdown_header_block(fixtures_dir):
    note = ok(parse(fixtures_dir / "parser" / "markdown-header.md"))
    assert note.source_file == "markdown-header.md"
    assert note.title == "Quote portal kickoff"
    assert note.meeting_date == date(2026, 9, 1)
    assert note.date_source == DATE_FROM_HEADER
    assert names(note) == ["Priya Nair", "Rahul Mehta", "Anita Desai"]
    assert note.attendees[0].email == "priya.nair@example.com"
    assert note.attendees[1].email is None
    assert note.warnings == ()
    assert text_lines(note)[-1] == (6, "- [ ] Anita to draft the brief by Friday")


def test_yaml_front_matter(fixtures_dir):
    note = ok(parse(fixtures_dir / "parser" / "yaml-front-matter.md"))
    assert note.title == "Team standup"
    assert note.meeting_date == date(2026, 9, 16)
    assert note.date_source == DATE_FROM_HEADER
    assert names(note) == ["Anita Desai", "Lena Fischer", "Meera Iyer"]
    assert note.warnings == ()
    # header lines are not part of the body; original line numbers are kept
    assert text_lines(note)[0] == (7, "## Action items")
    assert text_lines(note)[-1][0] == 8


def test_yaml_block_list_and_quoted_values(fixtures_dir):
    note = ok(parse(fixtures_dir / "parser" / "yaml-block-list.md"))
    assert note.title == "Planning: Q4"
    assert note.meeting_date == date(2026, 9, 9)
    assert names(note) == ["Anita Desai", "Sam Okafor"]


def test_both_styles_normalize_to_same_shape():
    md = ok(pb("# Meeting: T\nDate: 2026-09-16\nAttendees: A One, B Two\n- [ ] x\n"))
    yaml = ok(pb("---\ntitle: T\ndate: 2026-09-16\nattendees: [A One, B Two]\n---\n- [ ] x\n"))
    assert (md.title, md.meeting_date, md.attendees) == (
        yaml.title,
        yaml.meeting_date,
        yaml.attendees,
    )


def test_field_names_case_insensitive():
    md = ok(pb("# Meeting: T\nDATE: 2026-09-16\nattendees: A One\n"))
    assert md.meeting_date == date(2026, 9, 16)
    assert names(md) == ["A One"]
    yaml = ok(pb("---\nTitle: T\nDate: 2026-09-16\nAttendees: [A One]\n---\n"))
    assert yaml.meeting_date == date(2026, 9, 16)
    assert names(yaml) == ["A One"]


def test_blank_lines_inside_header_block_are_tolerated():
    note = ok(pb("# Meeting: T\n\nDate: 2026-09-16\n\nAttendees: A One\n\n- [ ] x\n"))
    assert note.meeting_date == date(2026, 9, 16)
    assert names(note) == ["A One"]
    assert text_lines(note) == [(7, "- [ ] x")]


def test_unclosed_front_matter_is_ignored_with_warning():
    note = ok(pb("---\ntitle: T\ndate: 2026-09-16\n- [ ] x\n", "2026-09-17-x.md"))
    assert note.date_source == DATE_FROM_FILENAME
    assert note.meeting_date == date(2026, 9, 17)
    assert any("never closed" in w for w in note.warnings)


# --- meeting date ------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("header", "expected"),
    [
        ("2026-09-01", date(2026, 9, 1)),
        ("9 September 2026", date(2026, 9, 9)),
        ("Monday, 14 September 2026", date(2026, 9, 14)),
    ],
)
def test_date_formats(header, expected):
    note = ok(pb(f"# Meeting: T\nDate: {header}\nAttendees: A One\n"))
    assert note.meeting_date == expected
    assert note.date_source == DATE_FROM_HEADER
    assert note.warnings == ()


def test_weekday_mismatch_warns_and_date_wins():
    # 14 September 2026 is a Monday
    note = ok(pb("# Meeting: T\nDate: Tuesday, 14 September 2026\nAttendees: A One\n"))
    assert note.meeting_date == date(2026, 9, 14)
    assert note.date_source == DATE_FROM_HEADER
    (warning,) = note.warnings
    assert "Tuesday" in warning and "Monday" in warning


def test_unparseable_date_falls_back_to_filename(fixtures_dir):
    path = fixtures_dir / "parser" / "unparseable-date.md"
    # The fixture's own name has no date prefix, so it is malformed as-is ...
    assert parse(path) == Malformed("unparseable-date.md", "no meeting date")
    # ... and the same content under a dated name falls back to the file-name date.
    note = ok(parse_bytes(path.read_bytes(), "2026-10-03-sales-pipeline.md"))
    assert note.meeting_date == date(2026, 10, 3)
    assert note.date_source == DATE_FROM_FILENAME
    assert names(note) == ["Meera Iyer", "Lena Fischer"]


def test_unparseable_header_date_uses_filename_date():
    note = ok(pb("# Meeting: S\nDate: sometime last week\nAttendees: A One\n", "2026-10-03-s.md"))
    assert note.meeting_date == date(2026, 10, 3)
    assert note.date_source == DATE_FROM_FILENAME
    assert any("sometime last week" in w and "2026-10-03" in w for w in note.warnings)


def test_missing_header_date_uses_filename_date():
    note = ok(pb("# Meeting: S\nAttendees: A One\n", "2026-10-03-s.md"))
    assert note.date_source == DATE_FROM_FILENAME
    assert any("no header date" in w for w in note.warnings)


def test_no_usable_date_anywhere_is_malformed():
    assert pb("- [ ] Sam to chase the vendor\n", "untitled.md") == Malformed(
        "untitled.md", "no meeting date"
    )
    assert pb("# Meeting: S\nDate: soon\n", "notes.md") == Malformed("notes.md", "no meeting date")


def test_impossible_filename_date_is_not_usable():
    assert pb("- x\n", "2026-13-45-x.md") == Malformed("2026-13-45-x.md", "no meeting date")


def test_header_date_wins_over_filename():
    note = ok(pb("# Meeting: T\nDate: 2026-09-16\n", "2026-01-01-x.md"))
    assert note.meeting_date == date(2026, 9, 16)
    assert note.date_source == DATE_FROM_HEADER


# --- attendees ---------------------------------------------------------------------------------


def test_missing_attendees_kept_with_warning(fixtures_dir):
    note = ok(parse(fixtures_dir / "parser" / "no-attendees.md"))
    assert note.attendees == ()
    assert note.warnings == ("no attendees listed",)


def test_empty_attendees_field_same_as_missing():
    note = ok(pb("# Meeting: T\nDate: 2026-09-16\nAttendees:\n"))
    assert note.attendees == ()
    assert note.warnings == ("no attendees listed",)


def test_duplicate_attendees_collapsed():
    note = ok(
        pb("# Meeting: T\nDate: 2026-09-16\nAttendees: Anita Desai, anita  desai, Sam Okafor\n")
    )
    assert names(note) == ["Anita Desai", "Sam Okafor"]


def test_duplicate_attendee_keeps_first_email_or_fills_missing_one():
    note = ok(pb("# Meeting: T\nDate: 2026-09-16\nAttendees: A One, A One <a@x.com>, B Two\n"))
    assert [(p.full_name, p.email) for p in note.attendees] == [
        ("A One", "a@x.com"),
        ("B Two", None),
    ]


def test_invalid_inline_email_dropped_with_warning():
    note = ok(
        pb("# Meeting: T\nDate: 2026-09-16\nAttendees: A One <not-an-email>, B Two <b@x.com>\n")
    )
    assert [(p.full_name, p.email) for p in note.attendees] == [
        ("A One", None),
        ("B Two", "b@x.com"),
    ]
    assert any("not-an-email" in w for w in note.warnings)


def test_attendee_person_fields():
    note = ok(pb("# Meeting: T\nDate: 2026-09-16\nAttendees:  Priya   Nair  \n"))
    (p,) = note.attendees
    assert (p.person_key, p.full_name, p.first_name) == ("priya nair", "Priya Nair", "Priya")
    assert p.label is None  # assigned later by the people registry


# --- body cleaning -----------------------------------------------------------------------------


def test_fence_comment_and_blockquote_removed_with_line_numbers(fixtures_dir):
    note = ok(parse(fixtures_dir / "parser" / "exclusions.md"))
    assert text_lines(note) == [(16, "- [ ] Sam to write the postmortem")]


def test_inline_comment_keeps_surrounding_text():
    note = ok(pb("# Meeting: T\nDate: 2026-09-16\n- [ ] Sam <!-- hidden --> to patch it\n"))
    assert text_lines(note) == [(3, "- [ ] Sam  to patch it")]


def test_multiline_comment_keeps_text_after_close():
    note = ok(pb("# Meeting: T\nDate: 2026-09-16\n<!-- a\nb\nc --> - [ ] Sam to patch\n"))
    assert text_lines(note) == [(5, " - [ ] Sam to patch")]


def test_fence_markers_inside_comment_and_comment_markers_inside_fence_are_inert():
    # line 3-5: a comment containing a fence marker; 7-10: a fence containing a comment opener
    text = (
        "# Meeting: T\nDate: 2026-09-16\n"
        "<!--\n```\n-->\n- [ ] a\n"
        "```\n<!--\n- [ ] b\n```\n- [ ] c\n"
    )
    note = ok(pb(text))
    assert text_lines(note) == [(6, "- [ ] a"), (11, "- [ ] c")]
    assert note.warnings == ("no attendees listed",)  # and no fence/comment warnings


def test_indented_fence_and_info_string():
    text = "# Meeting: T\nDate: 2026-09-16\n  ```md\n- [ ] x\n  ```\n- [ ] y\n"
    assert text_lines(ok(pb(text))) == [(6, "- [ ] y")]


def test_unclosed_fence_and_comment_run_to_eof_with_warning():
    note = ok(pb("# Meeting: T\nDate: 2026-09-16\n- [ ] a\n```\n- [ ] b\n"))
    assert text_lines(note) == [(3, "- [ ] a")]
    assert any("unclosed code fence" in w and "line 4" in w for w in note.warnings)
    note = ok(pb("# Meeting: T\nDate: 2026-09-16\n- [ ] a\n<!-- oops\n- [ ] b\n"))
    assert text_lines(note) == [(3, "- [ ] a")]
    assert any("unclosed HTML comment" in w and "line 4" in w for w in note.warnings)


def test_indented_blockquote_removed():
    note = ok(pb("# Meeting: T\nDate: 2026-09-16\n  > - [ ] x\n- [ ] y\n"))
    assert text_lines(note) == [(4, "- [ ] y")]


def test_zero_item_note_is_valid(fixtures_dir):
    note = ok(parse(fixtures_dir / "parser" / "zero-items.md"))
    assert note.meeting_date == date(2026, 9, 5)
    assert text_lines(note) == [(5, "Just a chat, nothing to do.")]


def test_headerless_file_with_date_in_name_keeps_whole_text_as_body():
    note = ok(pb("- [ ] Sam to chase\n- [ ] Anna to call\n", "2026-09-05-x.md"))
    assert note.title is None
    assert [n for n, _ in text_lines(note)] == [1, 2]


# --- malformed / encoding ----------------------------------------------------------------------


@pytest.mark.parametrize(
    "content", [b"", b"   \n\t\r\n", b"\xef\xbb\xbf", b"\xef\xbb\xbf \n", b"\xc2\xa0\n"]
)
def test_empty_or_whitespace_only(content):
    assert parse_bytes(content, "a.md") == Malformed("a.md", "empty file")


@pytest.mark.parametrize(
    "content",
    [
        b"\x00\x01\x02# Meeting\x00",
        b"# Meeting: T\nDate: 2026-09-16\n\x00",
        b"\x89PNG\r\n\x1a\n" + b"abc",
        b"\xff\xd8\xff\xe0 not text",
        b"GIF89a....",
        b"%PDF-1.7 ...",
        b"\xff\xfe#\x00 \x00",  # UTF-16 LE with BOM
        b"# Meeting: T\nDate: 2026-09-16\n\xe9\xe8\n",  # latin-1 bytes, invalid UTF-8
    ],
)
def test_binary_or_non_utf8_is_not_a_text_file(content):
    assert parse_bytes(content, "a.md") == Malformed("a.md", "not a text file")


def test_utf8_bom_and_crlf_supported():
    raw = b"\xef\xbb\xbf# Meeting: T\r\nDate: 2026-09-16\r\nAttendees: A One\r\n\r\n- [ ] x\r\n"
    note = ok(parse_bytes(raw, "a.md"))
    assert (note.title, note.meeting_date, names(note)) == ("T", date(2026, 9, 16), ["A One"])
    assert text_lines(note) == [(5, "- [ ] x")]
    assert all("\r" not in b.text for b in note.body)


def test_utf8_non_ascii_names():
    note = ok(pb("# Meeting: Café\nDate: 2026-09-16\nAttendees: Zoë Müller\n"))
    assert note.title == "Café"
    assert names(note) == ["Zoë Müller"]


def test_unreadable_file_reports_reason(tmp_path):
    missing = tmp_path / "nope.md"
    result = parse(missing)
    assert isinstance(result, Malformed)
    assert result.file == "nope.md"
    assert result.reason.startswith("unreadable: ")


def test_directory_is_unreadable_not_a_crash(tmp_path):
    result = parse(tmp_path)
    assert isinstance(result, Malformed)
    assert result.reason.startswith("unreadable: ")


def test_parse_reads_real_file_via_path_string(tmp_path):
    f = tmp_path / "2026-09-16-x.md"
    f.write_bytes(b"# Meeting: T\nDate: 2026-09-16\n")
    assert ok(parse(str(f))).source_file == "2026-09-16-x.md"


def test_result_objects_are_immutable():
    note = ok(pb("# Meeting: T\nDate: 2026-09-16\n"))
    with pytest.raises(AttributeError):
        note.title = "other"  # type: ignore[misc]


def test_parse_is_deterministic():
    text = "# Meeting: T\nDate: 2026-09-16\nAttendees: A One\n- [ ] x\n"
    assert pb(text) == pb(text)


# --- real sample notes -------------------------------------------------------------------------


def test_sample_malformed_files(sample_notes_dir):
    assert parse(sample_notes_dir / "2026-09-09-notes-final-v2.md") == Malformed(
        "2026-09-09-notes-final-v2.md", "empty file"
    )
    assert parse(sample_notes_dir / "scratch.md") == Malformed("scratch.md", "not a text file")
    assert parse(sample_notes_dir / "untitled.md") == Malformed("untitled.md", "no meeting date")


def test_sample_header_cases(sample_notes_dir):
    yaml = ok(parse(sample_notes_dir / "2026-09-16-standup.md"))
    assert yaml.meeting_date == date(2026, 9, 16) and len(yaml.attendees) == 3

    no_att = ok(parse(sample_notes_dir / "2026-09-23-standup.md"))
    assert no_att.attendees == () and "no attendees listed" in no_att.warnings

    fallback = ok(parse(sample_notes_dir / "2026-10-03-sales-pipeline.md"))
    assert fallback.meeting_date == date(2026, 10, 3)
    assert fallback.date_source == DATE_FROM_FILENAME
    assert fallback.warnings

    assert ok(parse(sample_notes_dir / "2026-09-09-qa-standup.md")).meeting_date == date(2026, 9, 9)
    long_form = ok(parse(sample_notes_dir / "2026-09-14-onboarding-flow-design.md"))
    assert long_form.meeting_date == date(2026, 9, 14) and long_form.warnings == ()


def test_sample_exclusions_leave_no_bait_lines(sample_notes_dir):
    incident = ok(parse(sample_notes_dir / "2026-09-21-incident-review.md"))
    assert not any("refund affected customers by Friday" in b.text for b in incident.body)
    assert any("refund affected customers" in b.text for b in incident.body)  # the real one

    security = ok(parse(sample_notes_dir / "2026-10-09-security-review.md"))
    bodies = "\n".join(b.text for b in security.body)
    assert "Owner to remediate" not in bodies
    assert "hardware tokens" not in bodies
    assert "Sam to enable MFA" in bodies


def test_every_sample_file_parses_without_raising(sample_notes_dir):
    md_files = sorted(p for p in sample_notes_dir.iterdir() if p.suffix.lower() == ".md")
    results = [parse(p) for p in md_files]
    malformed = {r.file for r in results if isinstance(r, Malformed)}
    assert malformed == {"2026-09-09-notes-final-v2.md", "scratch.md", "untitled.md"}
