# people: Task List

Based on [plan.md](plan.md) and [SPEC.md](SPEC.md). Section: M5. people (Dep: M2, M3c)

- [ ] T5.1 Load people directory file; validate email shape (one `@`, non-empty parts) with line-numbered errors; reject shared emails
- [ ] T5.2 Merge inline header emails into the directory
- [ ] T5.3 Registry: register attendees in ingest order; Person with person_key, names, email
- [ ] T5.4 Label assignment: first name, then numeric suffix (`Priya`, `Priya1`); stored labels never reassigned; stable under reordered re-ingest
- [ ] T5.5 Owner phrase resolution steps 1-3: unassigned words, group words, strip `@` and lowercase
- [ ] T5.6 Multiple owners (`&`, `and`): one item per owner
- [ ] T5.7 Parenthetical helpers (`Lena (with Priya)`) as collaborators
- [ ] T5.8 Full name / name with initial (`Priya N.`) matching against attendees
- [ ] T5.9 Bare first name: attendee match, else `ambiguous:<first>` with candidates for the report
- [ ] T5.10 Fallback to whole registry; unknown name kept as plain name with `no_email` flag
- [ ] T5.11 CLI lookup: full name, email, suffixed label; bare shared first name rejected with candidate list (name, email, label); unique first name accepted
- [ ] T5.12 Warnings for attendees without email (ingest continues)
- [ ] T5.13 Unit tests: two Priyas, two Rahuls, 9-attendee offsite note, `Anita & Rahul`, same person written three ways, label stability
