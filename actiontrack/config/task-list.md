# config: Task List

Based on [plan.md](plan.md) and [SPEC.md](SPEC.md). Section: M1. config (Dep: M0)

- [x] T1.1 Define settings and defaults: `data_dir`, `storage_backend`, `people_directory`, `today`, `fuzzy_threshold`, `mail_backend`
- [x] T1.2 Implement precedence: flag > env var > config file in data dir > default
- [x] T1.3 Validate values (bad date, threshold outside 0..1, unknown backend) with exit 2 and a message naming the setting
- [x] T1.4 Resolve paths relative to cwd and include them in error messages
- [x] T1.5 Unit tests: precedence, each invalid value, defaults
