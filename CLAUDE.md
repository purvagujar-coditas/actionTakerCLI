# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository layout: two unrelated projects

This repo holds two independent things that share nothing at the code level:

1. **actiontrack** (spec-only, no code yet): a CLI that ingests a folder of meeting notes (`.md`), extracts action items, resolves owners and due dates, dedups across meetings, stores them locally, and supports `list`, `done`, `followup`. Documented in [README.md](README.md), `actiontrack/<module>/{SPEC,plan,task-list}.md`, and `tests/` (SPEC/plan/task-list only; `unit/`, `e2e/`, `fixtures/` are empty). **No implementation exists.** Language is decided: **Python 3.11+, standard library where possible** (resolves assumption A1 in README.md). Gmail access is decided: use the **Gmail connector** (MCP `create_draft` tool, A2), kept behind a single `create_draft` function with a fake adapter for tests. The mechanism is **Claude-mediated**: the Python CLI never calls Gmail itself; it emits a draft payload (to, subject, body) that a Claude Code session turns into a Gmail draft via the connector. The payload format is still to be defined in the `mail` SPEC.
2. **Web app** (implemented): `server/` (Express 5 + TypeScript) and `client/` (React 19 + Vite), a JWT auth demo. See [WEB.md](WEB.md). Not connected to actiontrack.

`notes/notes/` is the sample meeting-notes input for actiontrack; `data/` is its (uncommitted) storage location.

## actiontrack commands

None yet: no Python package, test runner or lint config exists (tasks T0.1–T0.3 in README.md). Once scaffolded, record the install, test (including single-test) and lint commands here.

## Web app commands

Run from inside each directory (no root package.json, no tests or linter configured):

```
# server (http://localhost:4000)
cd server && npm install
cp .env.example .env        # JWT_SECRET must be >= 32 chars or startup fails (Zod-validated in src/config.ts)
npm run dev                 # tsx watch
npm run typecheck
npm run build && npm start  # tsc -> dist/

# client (http://localhost:5173, Vite proxies /api -> :4000)
cd client && npm install
npm run dev
npm run typecheck
npm run build               # tsc -b && vite build
```

## Web app architecture

- **Server**: `app.ts` builds the Express app (helmet, CORS limited to `CLIENT_ORIGIN`, 100kb JSON limit, 404 + error handlers); `index.ts` only calls `listen`. Routes in `routes/auth.ts` use `validateBody(Schema)` middleware, and `requireAuth` (Bearer JWT, sets `req.userId`) guards `/me`. Users live in an **in-memory Map** (`store/users.ts`) and are lost on restart; swap that module for a DB and keep its function signatures.
- **Client**: `api/client.ts` exposes a single `api(path, zodSchema, {json})` wrapper that prefixes `/api`, attaches the Bearer token, and **parses every response through a Zod schema**. Any 401 while a token is held triggers the unauthorized handler, which `AuthContext` registers as `logout`. The JWT is stored in `sessionStorage`. Routing is `App.tsx` with `ProtectedRoute` wrapping `/`.
- **Zod schemas are duplicated** in `client/src/schemas/auth.ts` and `server/src/schemas/auth.ts`. Change both together when altering request/response shapes.
- `server/.env` exists locally with a real `JWT_SECRET`; never print or commit it. The directory is not a git repo yet, so add a root `.gitignore` covering `.env`, `node_modules`, `dist` and `data/` before running `git init`.
- Server uses ESM with NodeNext-style `.js` import suffixes on TS files (e.g. `import ... from "./app.js"`); keep that convention.

## actiontrack architecture rules (when implementing)

Dependency flow: `cli -> parser -> extractor -> (dates, people) -> dedup -> storage`; `cli -> query -> status -> storage`; `cli -> followup -> mail`; `cli -> report`. `config` feeds every module; `domain` is shared.

- `domain` has no I/O. Only `storage` touches files, only `mail` touches Gmail, only `cli` prints or exits.
- `status` and `dates` never read the system clock; "today" and meeting date are parameters.
- Value objects are immutable; "overdue" is derived at read time, never stored.
- `followup` creates Gmail **drafts only**; `mail` exposes a single `create_draft` operation and must never import or expose send.
- Storage writes are atomic (temp file + rename, `.bak`, refuse corrupt files). Ingest must be idempotent: running twice on `notes/` yields identical stored data.
- Build order and per-module detail: README.md "Build order" and each module's `SPEC.md`/`plan.md`/`task-list.md`. Read the module's SPEC before implementing it.
