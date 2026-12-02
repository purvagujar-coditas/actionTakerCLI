# mail: Task List

Based on [plan.md](plan.md) and [SPEC.md](SPEC.md). Section: M9b. mail (Dep: M1)

- [ ] T9b.1 Interface with the single operation `create_draft(to, subject, body) -> {draft_id}` or error
- [ ] T9b.2 Fake in-memory adapter recording drafts
- [ ] T9b.3 Gmail adapter: create-draft only; clear errors for connector missing / unauthorised / network / rejected address; no retry
- [ ] T9b.4 Adapter selected via config `mail_backend`
- [ ] T9b.5 Test asserting the mail module exposes and references no send/forward/reply capability
- [ ] T9b.6 Verify Gmail connector wiring manually once (draft appears, nothing sent)
