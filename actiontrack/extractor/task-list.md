# extractor: Task List

Based on [plan.md](plan.md) and [SPEC.md](SPEC.md). Section: M4. extractor (Dep: M3c)

- [ ] T4.1 Recognise item forms: `-`/`*`/`+` checkboxes, `[x]`/`[X]` checked, nested (own item, keeps nesting level), `ACTION:` prefix, markdown table rows by Owner/Action/Due header names (any order)
- [ ] T4.2 Not-items: plain mentions, header/separator rows, tables without Owner/Action columns
- [ ] T4.3 Owner phrase split: text before first standalone `to`, `@name`, table Owner cell; kept verbatim
- [ ] T4.4 Due phrase split: markers `by before due until on from`, after dashes, trailing bare date, table Due cell; raw text passed on
- [ ] T4.5 Task cleanup: trailing ` - `, em dash, `,`
- [ ] T4.6 `@anita:` style with optional leading `to`
- [ ] T4.7 Non-date numbers stay in task (`5 customer quotes`, `10%`); `for Saturday 10 Oct` / `for November` are not due phrases
- [ ] T4.8 No `to` and no `@` gives empty owner phrase
- [ ] T4.9 Empty task text: skip with warning
- [ ] T4.10 Unit tests: every form, edge cases from samples (quote, fenced template, HTML comment give zero items; mixed bullet styles; items in prose without a heading)
