# dedup: Task List

Based on [plan.md](plan.md) and [SPEC.md](SPEC.md). Section: M7. dedup (Dep: M2, M5, M6)

- [ ] T7.1 Process items in meeting-date order, ties by filename
- [ ] T7.2 Match rule: same `owner_key` AND (same id OR fuzzy >= threshold on stop-word-filtered tokens); ambiguous owners merge only with same ambiguous first name
- [ ] T7.3 Choose and document the fuzzy metric (A4)
- [ ] T7.4 Merge: union of sources (file, line, meeting_date), task text from latest source
- [ ] T7.5 Due date from the most recent source that has one; keep earlier if latest has none
- [ ] T7.6 Status rules: `completed_via=cli` sticky; later `[x]` sets done via note; later `[ ]` after note-`[x]` reopens; re-ingest with no newer source changes nothing
- [ ] T7.7 Flags recomputed from latest source; `first_seen` kept, `last_seen` updated
- [ ] T7.8 Count `duplicates_merged`; list fuzzy-only merges with task text and sources
- [ ] T7.9 Unit tests: all "must merge" drift cases (Priya quote, Sam budget, Rahul schema doc, Karan freeze, Meera CTO call) and all "must stay separate" cases (Priya N./S., Rahul SSO, Karan budget vs spend, generic-word overlap)
- [ ] T7.10 Idempotency test: ingest twice gives identical items, no new ids or duplicate sources
