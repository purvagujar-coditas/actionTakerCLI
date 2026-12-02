# extractor: SPEC

## Purpose
Finds action-item lines in a note body and splits each into owner phrase, task text and due phrase. Output is raw text; resolution happens in dates and people.

## Input
Cleaned body lines with original line numbers (parser output).

## Recognised item forms
| Form | Example |
|---|---|
| Dash checkbox | `- [ ] Priya to send the revised quote by Friday` |
| Star or plus checkbox | `* [ ] Lena to run the customer survey, results due 15 October` and `+ [ ] Sam to propose...` |
| Checked, either case | `- [x] ...` and `- [X] ...` give checked = true |
| Nested checkbox | an indented `- [ ] Karan to validate targets...` under a parent item. Extracted as its own item. |
| ACTION prefix line | `ACTION: Karan to circulate the offsite summary tomorrow` (open item) |
| Markdown table row | `| Anita | Refresh the brand kit | 2026-10-09 |` under a header whose columns are Owner, Action, Due (any order, matched by header name) |

## Not items
- Lines without a checkbox that merely mention a task ("Rahul said an overview doc would help").
- Anything removed by the parser (code fences, HTML comments, blockquotes).
- Table header and separator rows, and tables without Owner/Action columns.

## Splitting a line
1. **Owner phrase**: the text before the first standalone `to` (or the `@name` token, or the table Owner cell). The extractor preserves these verbatim for the people module: `Priya`, `Priya N.`, `Priya S.`, `@anita`, `Anita & Rahul`, `Lena (with Priya)`, `Everyone`, `Team`, `Someone`, `TBD`.
2. **Task text**: everything after `to`, with the due phrase removed. A trailing separator such as ` - `, an em dash or `,` is cleaned up.
3. **Due phrase**: a trailing or inline phrase introduced by `by`, `before`, `due`, `until`, `on`, `from`, including after a dash (`... to Acme - by Friday`, `results due 15 October`, `proposal by 2026-10-09`). Table rows use the Due cell. The raw phrase is passed on unchanged.
4. `@anita:` style lines: `@name` is the owner phrase; the text after the colon is the task, and a leading `to` is optional.
5. Numbers that are not dates (`5 customer quotes`, `10%`, `first 50 invoices`) stay in the task text. Only text after a due marker, or a trailing bare date, is a due phrase.
6. `for Saturday 10 Oct` or `for November` describe the thing being scheduled, not a deadline; they stay in the task text (`for` is not a marker).
7. If no `to` and no `@` is present, the whole text is the task and the owner phrase is empty (resolved later to `unassigned`).

## Output per item
RawItem: source_file, line_no, checked, owner_text, task_text, due_text, marker_style, nesting_level. A nested item keeps its nesting level and is not merged with its parent.

## Edge cases from the samples
- Item-looking lines inside the quoted customer text, the fenced auditor template and the HTML comment produce **zero** items (`2026-09-21`, `2026-10-09`).
- Mixed bullet styles in one list (`2026-09-30-q4-offsite.md`, `2026-10-02-finance-sync.md`) all work.
- Items buried in long prose sections are found by line pattern, not by the `## Action items` heading. The heading is not required.
- A line with a checkbox but empty task text is skipped with a warning.

## Non-goals
No date arithmetic, no owner matching, no deduplication.
