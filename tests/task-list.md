# tests: Task List

Based on [plan.md](plan.md) and [SPEC.md](SPEC.md). Section: M11. Integration, e2e, hardening (Dep: M10)

- [ ] T11.1 Hand-written edge-case fixtures in `tests/fixtures/` for gaps not covered by `notes/`
- [ ] T11.2 e2e: `ingest notes/` with `--today 2026-12-02`, fake mail; assert files ignored (`.txt`), malformed (`2026-09-09-notes-final-v2.md`, `scratch.md`, `untitled.md`), exit 0
- [ ] T11.3 e2e: verify header cases (`2026-09-16-standup.md` YAML, `2026-09-23-standup.md` no attendees, `2026-10-03-sales-pipeline.md` filename fallback)
- [ ] T11.4 e2e: verify exclusions (`2026-09-21-incident-review.md`, `2026-10-09-security-review.md` produce zero items from quote/fence/comment)
- [ ] T11.5 e2e: labels `Priya`/`Priya1`, `Rahul`/`Rahul1`; ambiguous cases in `2026-09-17`, `2026-09-29`, `2026-10-07`, `2026-09-30`
- [ ] T11.6 e2e: re-ingest twice gives identical store; reordered ingest keeps labels
- [ ] T11.7 e2e: `done` persists across re-ingest while notes still show `[ ]`; later `[x]` in notes marks done
- [ ] T11.8 e2e: `list` combinations, `followup` per owner (overdue first, no-email refused, unassigned/group never emailed, `--dry-run`)
- [ ] T11.9 Review the fuzzy-merge list from the sample run against dedup "must merge / must stay separate"; tune threshold only if needed
- [ ] T11.10 Freeze exact counts from the verified run as e2e assertions (A5)
- [ ] T11.11 Run storage contract suite against local adapter in CI/local script
- [ ] T11.12 Layering check: no file I/O outside storage, no clock reads in dates/status, no Gmail imports outside mail
- [ ] T11.13 README with install, commands, people-directory format, data layout
