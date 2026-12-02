---
name: run
description: Launch this repo's apps to see a change working: the actiontrack Python CLI against notes/notes/, or the Express + React web app. Use when asked to run, start, try or verify a change in the real app.
---

# Run the apps

Pick the target from what changed. This repo has two unrelated projects.

## actiontrack CLI (Python 3.11+)

Only run once the relevant module is implemented (most are spec-only today; check that code exists under `actiontrack/` before assuming).

1. Use a throwaway data directory, never the real `data/`: set the storage location via config/env/flag per `actiontrack/config/SPEC.md`.
2. Ingest the samples: run the CLI's `ingest` on `notes/notes/`, then read the printed report.
3. **Idempotency check**: ingest a second time and diff the stored data. It must be identical.
4. Exercise `list`, `done <id>`, and `followup`. `followup` must only emit a draft payload; confirm nothing is sent.
5. Compare the report against the expected warnings in `actiontrack/report/SPEC.md` (for example, bare `Priya` in `2026-09-17-billing-migration-sync.md` flagged as ambiguous).

## Web app

Run each in its own directory; start the server first.

```
cd server && npm install && cp .env.example .env   # JWT_SECRET must be >= 32 chars
npm run dev          # http://localhost:4000
cd client && npm install && npm run dev   # http://localhost:5173, proxies /api -> :4000
```

Run in the background. Check `npm run typecheck` in both, then exercise register, login, and `/me`. Users are in memory and vanish on server restart.

## Report

State what you ran, what you observed, and anything you could not verify. If something failed, show the output.
