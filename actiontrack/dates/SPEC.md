# dates: SPEC

## Purpose
Turns a due phrase into a real calendar date, relative to the **meeting date** (never today). Returns "unresolved" instead of guessing.

## Input / output
`resolve(due_text, meeting_date) -> {date | none, status: resolved | none | unresolved}`
- `none`: no due phrase was given (item gets flag `no_date`).
- `unresolved`: a phrase exists but cannot be turned into a date (item gets flag `unresolved_date`; `due_text` is kept so it can still be shown).

## Conventions (weeks run Monday to Sunday)
| Phrase | Result |
|---|---|
| ISO date `2026-09-08` | that date |
| `10 Sep`, `Oct 3rd`, `15 October`, `9 Oct` | that day; year = meeting year, or the following year if that would put it more than 6 months before the meeting date |
| `Wed 16 Sep`, `Saturday 10 Oct` | the explicit date wins over the weekday |
| `Friday`, `by Friday`, `Wed`, `Mon` (any weekday, full or 3-letter) | the first such weekday **strictly after** the meeting date |
| `next Tuesday` | that weekday in the following calendar week |
| `tomorrow` | meeting date + 1 day |
| `EOD`, `today` | meeting date |
| `EOD tomorrow` | meeting date + 1 day |
| `end of week` | Friday of the meeting week (or meeting date if already past Friday) |
| `end of next week` | Friday of the following week |
| `end of month`, `by end of month` | last day of the meeting month |
| `mid-October`, `mid October` | the 15th of that month |
| month only (`November`) | not accepted as a deadline: unresolved |

## Rules
1. Matching is case-insensitive and ignores ordinal suffixes (3rd), commas and a leading marker word (`by`, `before`, `due`, `until`, `on`, `from`).
2. If a phrase contains more than one date expression, the first is used.
3. Impossible dates (`31 Sep`) are unresolved.
4. If the note's date came from the file name (`date_from_filename`), relative phrases still resolve against that date; absolute dates resolve as normal.
5. Never uses the system clock. The only inputs are the phrase and the meeting date. This keeps ingest repeatable.
6. Also used for the meeting date header formats listed in parser/SPEC.md, through a separate `parse_absolute_date(text)` entry point that accepts only absolute forms.

## Sample cases it must handle
`by Friday`, `by Wed`, `by Thursday`, `by tomorrow`, `by 2026-09-08`, `by 10 Sep`, `by end of next week`, `by end of month`, `by Oct 3rd`, `results due 15 October`, `by mid-October`, `by EOD`, `by EOD tomorrow`, `by Monday`, `by next Tuesday`, `from 9 Oct`, `on 2026-10-14`, `by 23 Oct`, `by 12 Oct`, `by Wed 16 Sep`.

## Non-goals
No time of day, no time zones, no holiday or working-day logic, no locale beyond English month and weekday names.
