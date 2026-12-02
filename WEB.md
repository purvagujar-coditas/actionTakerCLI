# Web app (client + server)

- `server/` — Node.js + Express + TypeScript, Zod validation, JWT auth, in-memory user store
- `client/` — React + TypeScript (Vite), Zod form validation, JWT in `sessionStorage`

## Run

```
cd server && npm install && npm run dev     # http://localhost:4000  (copy .env.example to .env first)
cd client && npm install && npm run dev     # http://localhost:5173  (proxies /api to :4000)
```

## API

| Method | Path | Auth | Body |
|---|---|---|---|
| POST | /api/auth/register | - | name, email, password |
| POST | /api/auth/login | - | email, password |
| GET | /api/auth/me | Bearer | - |
| GET | /api/health | - | - |

## Notes

- Token lives in `sessionStorage` (cleared when the tab closes). Any 401 on an authenticated call logs the user out.
- Users are in memory (`server/src/store/users.ts`) and are lost on restart; replace that module to add a DB.
- Zod schemas are duplicated in `client/src/schemas` and `server/src/schemas`. A shared package is the next step if they drift.
