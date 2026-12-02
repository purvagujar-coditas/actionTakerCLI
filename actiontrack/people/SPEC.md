# people: SPEC

## Purpose
Maintains the people registry (who exists, with what email and label) and turns an owner phrase from a note into a specific person, a group, an ambiguous marker, or `unassigned`.

## People directory (email source)
- Email is **mandatory for follow-up**. The sample notes carry no emails, so emails come from a **people directory** file inside the data folder (name, email). Inline `Name <email>` in a note header also counts and is added to the directory.
- Directory entries are matched by full name (person_key, see domain/SPEC.md).
- Email must look like an address (one `@`, non-empty parts). Invalid entries are rejected with a message naming the line.
- Two people may not share one email. A duplicate is an error.
- `ingest` does not fail when an email is missing. It reports each attendee without an email as a warning. `followup` refuses to draft for an owner without an email.

## Registry
- Every attendee seen in any ingested note becomes a Person (full name, first name, person_key, email if known).
- The registry is persisted through storage and is cumulative across runs.

## Labels for shared first names
1. A person's **label** is their first name.
2. When two or more different people share a first name, the first one registered keeps the plain label; the others get a numeric suffix in order of first registration: `Priya`, `Priya1`, `Priya2`.
3. Registration order follows the ingest order (sorted file name, then attendee order in the header).
4. Once assigned, a label is stored and **never reassigned**, even if an earlier-dated note is ingested later. Output stays stable.
5. Sample data: Priya Nair and Priya Shah, Rahul Mehta and Rahul Verma. Priya Nair is registered first (`2026-09-01`), so she is `Priya` and Priya Shah is `Priya1`. Rahul Mehta is `Rahul` and Rahul Verma is `Rahul1`.

## Resolving an owner phrase
Input: owner phrase, the note's attendee list, the registry. Steps, in order:
1. Empty phrase, `Someone`, `TBD`, `TBA`, `Nobody`, `?` gives `unassigned`.
2. `Everyone`, `Team`, `All`, `Everybody` gives `group:<word>`. It is stored and shown, but is never emailed.
3. Strip a leading `@` and lowercase.
4. **Multiple owners** (`Anita & Rahul`, `Anita and Rahul`): split and resolve each part. Each owner gets its own item with the same task (separate ids).
5. **Parenthetical helpers** (`Lena (with Priya)`): the first name is the owner. The names after `with` are collaborators, resolved the same way, stored on the item but not owners.
6. **Full name** or **name with initial** (`Priya N.`, `Priya S.`, `Priya Nair`): match an attendee whose first name matches and whose surname starts with the given initial or text. Exactly one match gives that person.
7. **Bare first name**: look among the note's attendees.
   - exactly one attendee has that first name: that person
   - more than one: `ambiguous:<first_name>`, flag `ambiguous_owner`, and the report lists the candidates (`2026-09-17`, `2026-09-29` for bare Priya; `2026-10-07` for bare Rahul)
   - none: step 8
8. **Fallback when the name is not among the attendees** or the note has no attendee list (`2026-09-23-standup.md`): look in the whole registry. One match gives that person; several give `ambiguous`; none gives an unregistered owner kept as a plain name with flag `no_email`.
9. Case-insensitive; surrounding punctuation ignored.

## Owner lookup from the CLI (`list --owner`, `followup <owner>`)
Accepted inputs: full name, email, or suffixed label (`Priya1`). A bare first name that is shared by two or more people is **rejected as ambiguous** (including the plain `Priya`), and the error lists each candidate with email and label. A first name held by only one person is accepted.

## Edge cases
- `2026-09-30-q4-offsite.md` has 9 attendees including both Priyas and both Rahuls. Bare `Priya` and `Rahul` there are ambiguous.
- `Priya N.` and `Priya S.` resolve even when both are present.
- Same person written differently across notes (`Priya`, `Priya N.`, `@anita`) resolves to the same person_key where the attendee list allows it.
- A person who changes label order after an earlier note appears later keeps the stored label.

## Non-goals
No fuzzy spelling correction of names. No lookup in external directories.
