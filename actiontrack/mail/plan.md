# mail: Plan

Module plan derived from [SPEC.md](SPEC.md). Overall context: see the root `README.md`.

## Purpose
Create a Gmail draft through the connector. It can never send.

## Depends on
config (`mail_backend`).

## Interface
`create_draft(to, subject, body) -> {draft_id}`. This is the only operation; no send, forward or reply.

## Key decisions
- Gmail adapter imports only the create-draft function.
- Failures return a clear error, no automatic retry.
- In-memory fake adapter for tests.
- Connector access path to confirm (open assumption A2 in the root README).

## Test focus
Fake adapter records drafts; test asserts no send capability is referenced; error mapping.

## Done when
- Every task in [task-list.md](task-list.md) is ticked.
- Behaviour matches [SPEC.md](SPEC.md) and its listed sample cases.
- The module respects the layering rules (no I/O, clock or Gmail access beyond what its spec allows).
