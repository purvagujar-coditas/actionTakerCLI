# config: SPEC

## Purpose
Holds the few settings that change behaviour, in one place, so no other module hard-codes paths or choices.

## Settings
| Setting | Default | Purpose |
|---|---|---|
| `data_dir` | `data/` | Where the local storage adapter keeps its files, including the people directory |
| `storage_backend` | `local` | Selects the repository adapter (a future database adapter is added here) |
| `people_directory` | `<data_dir>/people` file | Names and emails (people/SPEC.md) |
| `today` | system date | Override for the status engine; used by tests and `--today` |
| `fuzzy_threshold` | 0.85 | Dedup similarity cutoff |
| `mail_backend` | `gmail` | Selects the draft sender; `fake` for tests |

## Precedence
Command-line flag, then environment variable, then config file in the data folder, then default.

## Rules
- Invalid values (bad date, threshold outside 0 to 1, unknown backend) stop the program with exit code 2 and a message naming the setting.
- Paths are resolved relative to the current folder and printed in error messages.
- The module does not read or write notes or items.

## Non-goals
No secrets storage. No Gmail credentials live here; the connector handles authorisation.
