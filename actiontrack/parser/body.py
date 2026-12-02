"""Body cleaning: drop regions that must never yield action items, keeping line numbers."""

import re

from actiontrack.parser.models import BodyLine

_FENCE_OPEN = "```"
_FENCE_CLOSE = re.compile(r"\s*`{3,}\s*")


def _strip_comments(line: str, in_comment: bool) -> tuple[str, bool, bool]:
    """Remove HTML comment text from one line.

    Returns (remaining text, still inside a comment at end of line, whether any comment text
    was removed).
    """
    pieces: list[str] = []
    pos = 0
    touched = in_comment
    while pos < len(line):
        if in_comment:
            end = line.find("-->", pos)
            if end == -1:
                break
            pos = end + 3
            in_comment = False
        else:
            start = line.find("<!--", pos)
            if start == -1:
                pieces.append(line[pos:])
                break
            pieces.append(line[pos:start])
            touched = True
            in_comment = True
            pos = start + 4
    return "".join(pieces), in_comment, touched


def clean_body(lines: list[str], start: int) -> tuple[tuple[BodyLine, ...], list[str]]:
    """Clean `lines[start:]`. Returns surviving lines with original numbers, plus warnings.

    Removed: fenced code blocks (``` ... ```), HTML comments (inline or multi-line) and
    blockquote lines starting with `>`. An unclosed fence or comment runs to end of file.
    """
    kept: list[BodyLine] = []
    warnings: list[str] = []
    in_fence = False
    in_comment = False
    open_line = 0

    for idx in range(start, len(lines)):
        line_no = idx + 1
        line = lines[idx]

        if in_fence:
            if _FENCE_CLOSE.fullmatch(line):
                in_fence = False
            continue
        if not in_comment and line.lstrip().startswith(_FENCE_OPEN):
            in_fence = True
            open_line = line_no
            continue

        was_in_comment = in_comment
        text, in_comment, touched = _strip_comments(line, in_comment)
        if in_comment and not was_in_comment:
            open_line = line_no
        if touched and not text.strip():
            continue
        if text.lstrip().startswith(">"):
            continue
        kept.append(BodyLine(line_no, text))

    if in_fence:
        warnings.append(f"unclosed code fence starting at line {open_line}; rest of file ignored")
    if in_comment:
        warnings.append(f"unclosed HTML comment starting at line {open_line}; rest of file ignored")
    return tuple(kept), warnings
