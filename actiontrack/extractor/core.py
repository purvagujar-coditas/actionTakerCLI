"""extract(): find action-item lines in cleaned body lines and turn them into RawItems."""

import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass

from actiontrack.domain import RawItem
from actiontrack.extractor.split import split_item
from actiontrack.parser.models import BodyLine, ParsedNote

_CHECKBOX = re.compile(r"(?P<indent>[ \t]*)[-*+][ \t]+\[(?P<mark>[ xX])\][ \t]*(?P<text>.*)")
_BULLET = re.compile(r"(?P<indent>[ \t]*)(?:[-*+]|\d+[.)])[ \t]+")
_ACTION = re.compile(r"(?P<indent>[ \t]*)(?:[-*+][ \t]+)?ACTION[ \t]*:[ \t]*(?P<text>.*)")
_TABLE_SEPARATOR_CELL = re.compile(r":?-+:?")
_EMPTY_CELL = frozenset({"", "-", "–", "—", "n/a", "na"})
_OWNER_HEADERS = frozenset({"owner"})
_ACTION_HEADERS = frozenset({"action"})
_DUE_HEADERS = frozenset({"due", "due date"})
_TAB_WIDTH = 4


@dataclass(frozen=True)
class ExtractResult:
    items: tuple[RawItem, ...]
    warnings: tuple[str, ...]


def _width(indent: str) -> int:
    return len(indent.expandtabs(_TAB_WIDTH))


def _cells(line: str) -> list[str]:
    inner = line.strip()
    if inner.startswith("|"):
        inner = inner[1:]
    if inner.endswith("|") and not inner.endswith("\\|"):
        inner = inner[:-1]
    return [c.replace("\\|", "|").strip() for c in re.split(r"(?<!\\)\|", inner)]


def _cell(cells: list[str], index: int | None) -> str | None:
    """Cell text with whitespace collapsed; None for a missing column or an empty marker."""
    if index is None or index >= len(cells):
        return None
    value = " ".join(cells[index].split())
    return None if value.lower() in _EMPTY_CELL else value


def _is_separator_row(line: str) -> bool:
    if "|" not in line:
        return False
    cells = _cells(line)
    return bool(cells) and all(_TABLE_SEPARATOR_CELL.fullmatch(c) for c in cells)


def _is_table_line(line: str) -> bool:
    return line.lstrip().startswith("|")


class _Scanner:
    def __init__(self, source_file: str) -> None:
        self.source_file = source_file
        self.items: list[RawItem] = []
        self.warnings: list[str] = []
        self._indents: list[int] = []  # indent widths of enclosing list lines

    def _level(self, indent: str) -> int:
        width = _width(indent)
        while self._indents and self._indents[-1] >= width:
            self._indents.pop()
        level = len(self._indents)
        self._indents.append(width)
        return level

    def _add(self, line_no, checked, split, style, level, what) -> None:
        if not split.task_text:
            self.warnings.append(f"line {line_no}: {what} with empty task text; skipped")
            return
        self.items.append(
            RawItem(
                source_file=self.source_file,
                line_no=line_no,
                checked=checked,
                owner_text=split.owner_text,
                task_text=split.task_text,
                due_text=split.due_text,
                marker_style=style,
                nesting_level=level,
            )
        )

    def line(self, bl: BodyLine) -> None:
        text = bl.text
        if not text.strip():
            return
        if m := _CHECKBOX.fullmatch(text):
            level = self._level(m["indent"])
            self._add(
                bl.line_no, m["mark"] != " ", split_item(m["text"]), "bullet", level, "checkbox"
            )
        elif m := _ACTION.fullmatch(text):
            level = self._level(m["indent"]) if _BULLET.match(text) else self._reset_level()
            self._add(
                bl.line_no, False, split_item(m["text"]), "action-prefix", level, "ACTION line"
            )
        elif b := _BULLET.match(text):
            self._level(b["indent"])  # a plain bullet can be the parent of a checkbox
        elif _width(text[: len(text) - len(text.lstrip())]) == 0:
            self._indents.clear()  # unindented prose or a heading ends any list

    def _reset_level(self) -> int:
        self._indents.clear()
        return 0

    def table(self, rows: Sequence[BodyLine]) -> None:
        """`rows[0]` is the header, `rows[1]` the separator, the rest are data rows."""
        self._indents.clear()
        header = [c.lower() for c in _cells(rows[0].text)]

        def column(names: frozenset[str]) -> int | None:
            return next((i for i, h in enumerate(header) if h in names), None)

        owner_col, action_col, due_col = (
            column(_OWNER_HEADERS),
            column(_ACTION_HEADERS),
            column(_DUE_HEADERS),
        )
        if owner_col is None or action_col is None:
            return  # not an action table
        for bl in rows[2:]:
            cells = _cells(bl.text)
            if all(c in _EMPTY_CELL for c in cells):
                continue
            task = _cell(cells, action_col)
            if task is None:
                self.warnings.append(f"line {bl.line_no}: table row with empty task text; skipped")
                continue
            self.items.append(
                RawItem(
                    source_file=self.source_file,
                    line_no=bl.line_no,
                    checked=False,
                    owner_text=_cell(cells, owner_col),
                    task_text=task,
                    due_text=_cell(cells, due_col),
                    marker_style="table-row",
                    nesting_level=0,
                )
            )


def extract(body: Iterable[BodyLine], source_file: str) -> ExtractResult:
    """Find every action item in `body` (parser output). The `## Action items` heading is not
    required: items are recognised by line pattern anywhere in the body.
    """
    lines = list(body)
    scanner = _Scanner(source_file)
    i = 0
    while i < len(lines):
        bl = lines[i]
        nxt = lines[i + 1] if i + 1 < len(lines) else None
        if (
            _is_table_line(bl.text)
            and nxt is not None
            and nxt.line_no == bl.line_no + 1
            and _is_table_line(nxt.text)
            and _is_separator_row(nxt.text)
        ):
            j = i + 2
            while (
                j < len(lines)
                and lines[j].line_no == lines[j - 1].line_no + 1
                and _is_table_line(lines[j].text)
            ):
                j += 1
            scanner.table(lines[i:j])
            i = j
            continue
        scanner.line(bl)
        i += 1
    return ExtractResult(tuple(scanner.items), tuple(scanner.warnings))


def extract_note(note: ParsedNote) -> ExtractResult:
    """Convenience wrapper: extract from a ParsedNote's body."""
    return extract(note.body, note.source_file)
