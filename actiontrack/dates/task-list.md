# dates: Task List

Based on [plan.md](plan.md) and [SPEC.md](SPEC.md). Section: M3a. dates (Dep: M2)

- [x] T3a.1 `resolve(due_text, meeting_date)` returning `{date|none, status}` (`resolved|none|unresolved`)
- [x] T3a.2 Absolute forms: ISO, `10 Sep`, `Oct 3rd`, `15 October`, `Wed 16 Sep` (explicit date wins), year inference (more than 6 months before meeting rolls to next year)
- [x] T3a.3 Weekday forms: `Friday`/`by Wed`/`Mon` (strictly after meeting date), `next Tuesday` (following calendar week, Mon-Sun)
- [x] T3a.4 Relative forms: `tomorrow`, `EOD`, `today`, `EOD tomorrow`, `end of week` (Friday or meeting date if past), `end of next week`, `end of month`, `mid-October`
- [x] T3a.5 Rules: case-insensitive, strip ordinals/commas/marker words (`by before due until on from`), first date expression wins, impossible dates unresolved, month-only unresolved
- [x] T3a.6 Honour `date_from_filename` (relative resolves against that date)
- [x] T3a.7 `parse_absolute_date(text)` for header dates only (absolute forms)
- [x] T3a.8 Guard: module never reads the system clock
- [x] T3a.9 Unit tests: all 20 sample phrases from the spec, impossible date, month-only, unresolved text, year rollover
