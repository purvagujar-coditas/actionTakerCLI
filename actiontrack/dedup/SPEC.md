# dedup: SPEC

## Purpose
Merges the same action item repeated across several meetings into one stored item, and decides the merged item's status and due date.

## Input / output
Input: resolved items (owner, normalized task, due date, checked state, source) from all notes in the run, plus existing stored items. Output: the set of items to upsert, with merge counts for the report.

## When two items are duplicates
1. **Same owner_key.** Different owners never merge, even with identical text. (`Priya` ambiguous items merge only with other ambiguous items of the same first name.)
2. **Same normalized task**, or near-identical after normalization (fuzzy similarity at or above a configurable threshold, default 0.85, on word tokens after removing stop words).
3. Same id means certain duplicate; the fuzzy check catches wording drift.

## Wording drift that must merge (from the samples)
- `Priya to send the revised quote to Acme by Friday` / `Priya N. to send revised quote to Acme - by Friday` / `[x] Priya to send the revised quote to Acme`.
- `Sam to confirm cloud budget with finance` repeated on 09-01, 09-15 (with a date) and 09-22 (done).
- `Rahul to review the schema mapping doc by Monday` and `Rahul to review the schema mapping doc`.
- `Karan to freeze invoice edits from 9 Oct` on 09-29 and 10-08.
- `Meera to book the renewal call with Acme's CTO` across 09-10, 09-28 and 10-14.

## Must stay separate
- Same words, different owners: `Priya N. to notify customers...` vs `Priya S. ...`.
- Similar but different tasks: `Rahul to estimate the SSO work` vs `Rahul to start SSO spike`; `Karan to validate targets against the budget` vs `Karan to approve the Q4 cloud spend`.
- Items found in different meetings that only share generic words ("review", "update").

## Merge rules
Processed in meeting-date order (ties broken by file name).
- **Sources**: union of all sources, each kept with file and line.
- **Task text**: the text from the most recent source.
- **Due date**: the due date from the **most recent source that has one**. An earlier date is not kept. If the latest source has none, keep the earlier one.
- **Status** (recorded status only):
  1. If `completed_via = cli`, the item stays done. A later note showing `- [ ]` does **not** reopen it.
  2. Otherwise the status from the most recent source wins: a later `[x]` marks it done (`completed_via = note`); a later `[ ]` after an earlier `[x]` from a note reopens it.
  3. A re-ingest that adds no newer source changes nothing.
- **Flags**: union, then recomputed from the latest source (for example, `no_date` is removed once a dated source appears).
- **first_seen** is kept from the first time the item existed; **last_seen** is the latest meeting date.

## Idempotency
Ingesting the same folder twice must produce identical stored items, no new ids, no duplicate sources, and identical counts except for "already known".

## Reporting
Each merge increments `duplicates_merged`. Items merged only via the fuzzy path are also listed (task text and sources) so wrong merges can be spotted.

## Non-goals
No cross-owner merging, no semantic/AI matching.
