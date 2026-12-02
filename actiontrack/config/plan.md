# config: Plan

Module plan derived from [SPEC.md](SPEC.md). Overall context: see the root `README.md`.

## Purpose
Single home for the few settings that change behaviour, so no other module hard-codes paths or choices.

## Depends on
domain-free; consumed by every module.

## Interface
Settings object built from flags, env vars, config file in the data folder, and defaults (`data_dir`, `storage_backend`, `people_directory`, `today`, `fuzzy_threshold`, `mail_backend`).

## Key decisions
- Precedence: flag, then env var, then config file, then default.
- Invalid values stop the program with exit 2 and a message naming the setting.
- Never reads or writes notes or items; never stores secrets.

## Test focus
Precedence order, each invalid value (bad date, threshold outside 0..1, unknown backend), defaults, path shown in errors.

## Done when
- Every task in [task-list.md](task-list.md) is ticked.
- Behaviour matches [SPEC.md](SPEC.md) and its listed sample cases.
- The module respects the layering rules (no I/O, clock or Gmail access beyond what its spec allows).
