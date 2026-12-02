# domain: SPEC

## Purpose
Defines the plain data objects shared by every module and the rules for building identities. Contains no I/O, storage or parsing logic.

## Objects
**Note**: source_file, meeting_date (date or none), date_source (`header` | `filename`), title, attendees (list of Person refs, may be empty), raw_items (list of RawItem), warnings.

**RawItem** (extractor output, before resolution): source_file, line_no, checked (bool), owner_text, task_text, due_text, marker_style (`bullet` | `action-prefix` | `table-row`), nesting_level.

**Person**: person_key, full_name, first_name, label, email (may be none until the directory supplies it).

**Item** (the stored action item):
- id: stable short id (see below)
- owner_key, owner_label: a person, or one of the special owners below
- task: normalized display text of the task (due phrase and owner phrase removed)
- due_date: real date or none
- due_text: the original due phrase (kept even when unresolved)
- status_recorded: `open` or `done` (overdue is never stored)
- completed_via: `note` | `cli` | none, plus completed_at
- sources: list of {file, line, meeting_date}
- collaborators: list of person_keys (from "with Priya")
- flags: any of `no_owner`, `ambiguous_owner`, `group_owner`, `no_date`, `unresolved_date`, `date_from_filename`
- first_seen, last_seen

**IngestRun**: run_id, started_at, folder, counters, per-file results (defined in report/SPEC.md).

## Special owners
| owner_key | Used when |
|---|---|
| `unassigned` | no owner could be read: "Someone to...", "TBD to...", no subject at all |
| `group:<word>` | "Everyone", "Team", "All": a group, not a person |
| `ambiguous:<first_name>` | a bare first name that matches more than one attendee (see people/SPEC.md) |

## Identity rules
1. **person_key** = full name, lowercased, whitespace collapsed. It does not depend on email, so adding an email later never changes any id.
2. **Item id** = first 8 hex characters of SHA-256 over `owner_key + "|" + normalized_task`. If two different items collide on 8 characters, both extend to 12.
3. **normalized_task**: lowercase; punctuation removed; leading articles (a, an, the) and a leading "to" removed; owner and due phrases removed; whitespace collapsed.
4. Due date, source file, status and meeting date are **never** part of the id. A changed deadline updates the item; it does not create a new one.
5. Same task for two different owners gives two different ids.

## Invariants
- Objects are immutable value objects. Modules return new objects and do not mutate shared ones.
- Dates are calendar dates with no time zone.
