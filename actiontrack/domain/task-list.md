# domain: Task List

Based on [plan.md](plan.md) and [SPEC.md](SPEC.md). Section: M2. domain (Dep: M0)

- [ ] T2.1 Frozen dataclasses: Note, RawItem, Person, Item, IngestRun
- [ ] T2.2 Special owners: `unassigned`, `group:<word>`, `ambiguous:<first_name>`
- [ ] T2.3 `person_key` (lowercase, whitespace collapsed)
- [ ] T2.4 `normalized_task` (lowercase, strip punctuation, leading a/an/the and "to", remove owner and due phrases)
- [ ] T2.5 `item_id` (SHA-256 of `owner_key|normalized_task`, first 8 hex; extend to 12 on collision)
- [ ] T2.6 Unit tests: same task different owner gives different ids; due date/status/source never affect id; collision extension
