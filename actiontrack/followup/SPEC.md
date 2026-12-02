# followup: SPEC

## Purpose
Builds one follow-up email (subject and body) for one owner, covering their open and overdue items. It builds the content only; creating the Gmail draft is the mail module's job.

## Input
Owner (person with email), their open and overdue item views (from query), today's date.

## Preconditions
- The owner is a real person with an email. `unassigned`, `group:*` and `ambiguous:*` owners cannot be emailed and are rejected here (the CLI shows why).
- At least one open or overdue item. Otherwise there is nothing to compose.

## Subject
`Action items follow-up: <N> open, <M> overdue` (counts are of the items listed, overdue counted separately from open).

## Body
1. Greeting using the owner's first name (full name if a first name is shared, so two Priyas are never confused).
2. One line stating the number of items.
3. **Overdue** section first, most days overdue first. Each line: task, original due date, days overdue, meeting it came from (date and title) plus the source file name. If the item came from several meetings, the most recent is shown with "(also raised on <dates>)".
4. **Open** section: due soonest first, items with no due date at the end, marked "no due date".
5. A closing line asking the owner to reply with updates or to mark items done.
6. Plain text, no HTML, short lines. Items done are never included.

## Rules
- Dates are printed as `Fri 10 Oct 2026` style, unambiguous, no relative words.
- Items flagged `unresolved_date` show the original phrase ("due: 'sometime last week'").
- Collaborator names are shown on items where the owner has helpers (`with Priya`).
- Deterministic output: same data and today give the same text, so it is testable.

## Not covered by this module
- Items for unassigned owners and groups: the CLI/report lists them separately as "needs an owner"; they are never in anyone's email.
- Sending: nothing in this module can send mail.

## Non-goals
No templating by users, no HTML, no attachments, no scheduling.
