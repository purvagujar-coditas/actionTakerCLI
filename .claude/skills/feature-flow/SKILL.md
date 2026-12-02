---
name: feature-flow
description: Ship a finished actiontrack module and start the next one. Creates/pushes the feature branch, merges to main when the user says they have reviewed it, then branches for the next module in the build order. Use when the user says "ship this", "merge it and start the next feature", or wants the branch, push, merge, next-branch routine.
---

# Feature flow (one module per branch)

Work on actiontrack proceeds one module (or tightly related pair) per branch, in the build order in `README.md`. This skill is the hand-off routine between two such branches.

## Rules

- **Never merge to `main` or push `main` without the user saying, in this request, that they reviewed it.** "I have reviewed it" or "merge it" counts; silence or earlier approval does not.
- Never force-push, never rewrite history, never skip hooks.
- Do not commit secrets or local files (`.env`, `.claude/settings.local.json`, `data/`). `.gitignore` covers these; still check `git status` before adding.
- Stage explicit paths (`actiontrack tests`, plus any doc you changed), not `git add -A`.
- End commit messages with the attribution line from the session's system reminder.

## Steps

1. **Check state**: `git status -sb`, `git remote -v`, `git branch --show-current`. If there is no remote, stop and tell the user; do not invent one.
2. **Verify before shipping**: `python -m pytest -q` and `python -m ruff check actiontrack tests` and `python -m ruff format --check actiontrack tests` must pass. If not, fix or report; do not ship red.
3. **Branch**: if on `main`, `git switch -c feature/<module-or-topic>` (kebab-case, e.g. `feature/dates-resolve`). If already on a feature branch, stay on it.
4. **Commit**: one commit with a subject plus a short bullet body saying what changed and why. Tick the matching `task-list.md` boxes in the same commit.
5. **Push**: `git push -u origin <branch>`.
6. **Merge (only with the user's go-ahead for this request)**: `git switch main`, `git merge --no-ff <branch>`, re-run `python -m pytest -q` on main, then `git push origin main`. On a conflict, stop and report; do not resolve silently.
7. **Next feature**: pick the next unbuilt module from `README.md` "Build order" (each step may depend only on earlier ones), `git switch -c feature/<next>`, and read that module's `SPEC.md`, `plan.md` and `task-list.md` before writing code.
8. **Report**: branch names, commit hashes, test result, what was merged, and which module you started.

## Module conventions to carry over

- Follow `CLAUDE.md` architecture rules (no I/O outside `storage`, no clock in `dates`/`status`, `mail` is draft-only).
- Tests go in `tests/unit/test_<module>.py`; small inputs in `tests/fixtures/<module>/`. Tests never use the real clock or Gmail.
- Where a spec is silent, choose a default, note it in the final report, and keep it covered by a test.
