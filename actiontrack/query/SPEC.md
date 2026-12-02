# query: SPEC

## Purpose
Backs `actiontrack list` and supplies the item sets for follow-up. Applies filters and sorting.

## Filters
| Filter | Behaviour |
|---|---|
| `owner` | Resolved through the people module to a person_key. Items whose owner_key matches. Collaborators are not matched. A shared first name is an error, not a guess (people/SPEC.md). |
| `status` | `open`: recorded open and not overdue. `done`: recorded done. `overdue`: recorded open and due date before today. Statuses are mutually exclusive; `open` does **not** include overdue items. |
| `due_before` | Strictly before the given date. Items with no due date are excluded. Done items are included unless combined with a status filter. |

Filters combine with AND. No filter returns everything.

## Special owners in filters
- `--owner unassigned` lists items with no owner.
- Group items (`group:everyone`) can be listed with `--owner everyone` or `--owner team`.
- Ambiguous-owner items (`ambiguous:priya`) are listed with `--owner "priya (ambiguous)"`; they never appear under either Priya.

## Sorting
Due date ascending (earliest first), items without a due date last, then owner label, then task text. Stable and deterministic.

## Output of the service
A list of item views: the stored item plus `effective_status` and `days_overdue`. Rendering is the CLI's job.

## Follow-up helper
`open_and_overdue_for(owner_key)` returns the items with effective status open or overdue, for the follow-up composer, sorted overdue first.

## Non-goals
No full-text search, no pagination, no free-form query language.
