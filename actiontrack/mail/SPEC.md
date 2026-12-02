# mail: SPEC

## Purpose
Creates a **draft** in Gmail through the Gmail MCP connector. It never sends. It isolates mail behind a small interface so the rest of the system never depends on Gmail.

## Interface
`create_draft(to, subject, body) -> {draft_id}` or an error. This is the **only** operation the interface exposes. There is no send, forward or reply operation, and none may be added.

## Gmail adapter behaviour
1. Calls the connector's create-draft function only. No other Gmail function is imported or reachable from the adapter.
2. `to` is a single address taken from the people directory. Subject and body come from the follow-up composer unchanged.
3. On success returns the draft id and the CLI prints it.
4. On failure (connector missing, not authorised, network, rejected address) returns a clear error and the CLI exits 1. The items are not changed, and nothing is retried automatically.
5. No attempt is made to detect an existing draft. Each run creates a new draft; the CLI says so, and `--dry-run` previews without creating.

## Safety guarantees
- A test checks that the adapter module references no send capability.
- The CLI has no flag that sends mail.
- The people-directory email is shown in the CLI output so the user can confirm the recipient before opening the draft.

## Fake adapter for tests
An in-memory implementation of the same interface records drafts so follow-up flows can be tested without Gmail.

## Non-goals
No sending, no label management, no reading the mailbox, no multi-recipient or CC logic.
