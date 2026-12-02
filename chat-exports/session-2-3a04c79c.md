# Session 2 (3a04c79c), started 2026-12-02T10:58:19.870Z

## User

<ide_opened_file>The user opened the file c:\Users\Coditas-Admin\Desktop\actionTakerCLI\actiontrack\cli\SPEC.md in the IDE. This may or may not be related to the current task.</ide_opened_file>
create a plan.md and based on that create task-list.md across all the modules

## Claude

I'll start by looking at the project structure and the spec.

## Claude

Both files go at the repo root. The specs don't pick a language, so I'm assuming Python and flagging that in the plan.

## Claude

I've written [plan.md](plan.md) and [task-list.md](task-list.md) at the repo root, from all 14 module specs and `tests/SPEC.md`. Nothing has been run or built yet.

**plan.md** covers the assumptions, the module layering rules, and the build order M0 to M11. It also covers the ingest pipeline, the risks, and the definition of done.

**task-list.md** has about 170 checkbox tasks, grouped by module:
- **Order:** the groups follow the build order. Each has "Dep:" prerequisites and tasks that reference the spec rules.
- **Tests:** unit tests sit within each module. Milestone M11 holds the e2e tests over `notes/`, with fixed `--today 2026-12-02` and the fake mail adapter.
- **Gating checks:** M11 also has the storage contract suite, a "mail has no send" check, and a layering check.

Two points I assumed because the specs don't settle them:
- **Language:** I assumed Python 3.11+ with the standard library. Tell me if you want something else and I'll adjust both files.
- **Gmail connector:** the specs don't say how a CLI reaches it. The plan isolates it behind `create_draft` and keeps the fake adapter for tests. Task T0.4 asks you to confirm the access path before the mail module is built.

I also left the fuzzy-match metric open (task T7.3). The spec gives only the 0.85 threshold, so the metric has to be chosen and tested.

## User

<ide_opened_file>The user opened the file c:\Users\Coditas-Admin\Desktop\actionTakerCLI\plan.md in the IDE. This may or may not be related to the current task.</ide_opened_file>
the plan.md and task-list.md files for the respective modules were supposed to be made inside the module itself

## Claude

Understood: each module gets its own plan and task list. I'll split the tasks by module and write a module-specific plan for each, keeping the root files as the overall index.

## Claude

Each module now has its own `plan.md` and `task-list.md` inside its folder, 30 files in total.

They cover the 14 modules under `actiontrack/` (config, domain, dates, status, parser, extractor, people, storage, dedup, query, report, followup, mail, cli) plus `tests/`.

- **`plan.md`:** each has the module's purpose, what it depends on, its interface, key decisions, test focus and a done-when checklist.
- **`task-list.md`:** each holds that module's slice of the master list, with the original task IDs kept (for example `T3a.1` in dates).

The repo-level [plan.md](plan.md) and [task-list.md](task-list.md) are still there as the overall index. The scaffold tasks (M0), the build order and the open assumptions only appear in those two files, so I kept them. If you'd rather have only the per-module files, I can delete the root pair.

I haven't read through the generated module files in full. I only checked the output of one of them, `actiontrack/dates/task-list.md`.

## User

delete the root plan.md and task-list.md if we do not need them

## Claude

I haven't deleted them, because we still need them. They hold things the module files don't:
- **Build order:** the dependency order between modules.
- **Scaffold tasks (M0):** T0.1 to T0.4, which belong to no single module.
- **Open assumptions:** the language choice, how the Gmail connector is reached, and the fuzzy-match metric. The `mail` and `dedup` plans point to these.
- **Ingest pipeline and risks:** both cut across modules.

Every module `plan.md` also says "see the repo-level `plan.md`", so deleting it would leave dead references.

If you still want them gone, I can fold the build order, scaffold tasks and assumptions into a short `README.md` first. I would then update the module references and delete the two files. Do you want that?

## User

yes, fold them into a README and delete

## Claude

I folded the contents of the root `plan.md` and `task-list.md` into a new root [README.md](README.md), then deleted both files.

- **README contents:** it now holds the open assumptions (A1 to A5), the architecture rules, the build order, the scaffold tasks T0.1 to T0.4, the ingest pipeline, the risks and the definition of done.
- **References:** the module `plan.md` files used to say "see the repo-level `plan.md`" and "in the root plan". I changed them to point at the root `README.md`. A search finds no remaining references to the deleted files.

The per-module `plan.md` and `task-list.md` files are unchanged apart from those references.
