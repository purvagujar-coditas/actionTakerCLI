---
name: security-review
description: Security review of this repo's pending changes, covering the Express/React JWT auth demo and the actiontrack mail/storage modules. Use before shipping auth, mail, storage, or input-parsing changes.
---

# Security review for this repo

Review the pending changes (or files the user names). Report only real, exploitable or policy-violating issues with `file:line` and a concrete scenario.

## Web app (server/ and client/)

- **Secrets**: `JWT_SECRET` is Zod-validated (>= 32 chars) in `server/src/config.ts`; ensure no weakening, no default fallback, and no `.env` committed.
- **JWT**: algorithm pinned on verify, expiry set, `requireAuth` applied to every protected route, token errors never leak details.
- **Auth routes**: passwords hashed (not plain or fast hash), constant-time compare, no user enumeration via error messages or timing, rate limiting considered for login.
- **Input**: every body goes through `validateBody(Schema)`; 100kb JSON limit kept; no unvalidated `req.params`/`req.query`.
- **HTTP hardening**: helmet kept, CORS limited to `CLIENT_ORIGIN` (no `*` with credentials), error handler does not return stack traces.
- **Client**: JWT in `sessionStorage` is XSS-exposed, so check for `dangerouslySetInnerHTML`, unsanitised rendering, and tokens in URLs or logs. Responses must still pass through Zod.
- **Schema drift**: client and server Zod schemas must match; a loosened server schema can bypass validation.
- **Dependencies**: flag newly added packages that are unmaintained or unnecessary.

## actiontrack (Python)

- **Mail**: `mail` must expose only `create_draft`; any send capability, import or MCP send tool use is a blocker. Drafts must not be created from unvalidated recipients; check header/body injection (newlines in to/subject).
- **Privacy**: meeting notes and email addresses must not be logged or sent to external services other than the Gmail draft path.
- **Files**: `storage` writes atomically, refuses corrupt files, and ingest rejects non-text or path-traversing input; never follow paths outside the notes folder.
- **Parsing**: regexes on untrusted notes should not allow catastrophic backtracking; no `eval`, `pickle`, or shell invocation on note content.
- **Secrets**: no tokens or credentials in code, fixtures, or `data/`.

## Output

Findings ranked by severity, each with evidence and a fix suggestion. If nothing is found, say so plainly. Do not modify code unless asked.
