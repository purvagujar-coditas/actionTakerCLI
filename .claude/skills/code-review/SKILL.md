---
name: code-review
description: Review actiontrack (Python CLI) changes against this repo's CLAUDE.md architecture rules and the module's SPEC.md. Use after implementing or modifying any module under actiontrack/, or when asked to review actiontrack code.
---

# actiontrack code review

Review the changed files (or the module the user names). For each module touched, read `actiontrack/<module>/SPEC.md` first and check the code against it.

## Architecture rules to verify (from CLAUDE.md)

Dependency flow: `cli -> parser -> extractor -> (dates, people) -> dedup -> storage`; `cli -> query -> status -> storage`; `cli -> followup -> mail`; `cli -> report`. `config` feeds every module; `domain` is shared. Flag any import that goes against this direction.

- **I/O boundaries**: `domain` has no I/O. Only `storage` touches files. Only `mail` touches Gmail. Only `cli` prints or exits (`print`, `sys.exit`, `input`).
- **No clock reads** in `status` or `dates` (`datetime.now`, `date.today`, `time.time`). "Today" and meeting date must be parameters.
- **Immutability**: value objects are frozen (`@dataclass(frozen=True)`, tuples not lists). "Overdue" is derived at read time and never stored.
- **Mail**: `followup` creates Gmail drafts only. `mail` exposes a single `create_draft` and must never import, define or reference send. The CLI never calls Gmail; it emits a draft payload (to, subject, body) for a Claude Code session to turn into a draft. A fake adapter exists for tests.
- **Storage**: writes are atomic (temp file + rename), keep a `.bak`, and refuse corrupt files.
- **Idempotent ingest**: running ingest twice on `notes/` must yield identical stored data. Look for non-deterministic IDs, timestamps written on every run, unordered iteration.
- **Stdlib first**: Python 3.11+; flag third-party dependencies that are not justified.
- **Report determinism**: output sorted by file name then line; long lists shortened with "and N more".

## Output

Report findings most severe first, each with `file:line`, the rule or SPEC clause violated, and a concrete failure scenario. Separate real bugs from style nits. Do not pad: if nothing is wrong, say so. Do not fix anything unless the user asks.
