# Session 3 (6e42da88), started 2026-12-02T11:05:07.175Z

## User

set up the FE and BE for this project with the follwoing stack:
React.js + Typescript 
Zod for validation 
Node.js + express
Auth flow with JWT + session storage
ask me questions if you need more specifications regarding the stack

## Claude

Now the client.

## Claude

Typecheck/build the client, then smoke-test the server.

## Claude

All behave correctly. Stopping the test server and adding a README.

## Claude

I've set up the backend in `server/` and the frontend in `client/`, with register, login and a protected home page. Both typecheck, the client builds with Vite, and I tested the API by hand with curl.

The curl checks covered register, `/me` with a valid token, login with a wrong password, invalid register input, and `/me` with no token. Each returned the expected response. I didn't run the React UI in a browser.

**Backend (`server/`)**
- Express with helmet and CORS, written in TypeScript.
- Zod validates the environment variables and the register and login bodies. Validation errors come back as a list of field-level issues.
- Endpoints are `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me` and `GET /api/health`.
- Passwords are hashed with bcrypt. The JWT lasts 1 hour and is checked by a Bearer-token middleware.
- Users are stored in memory, as you chose, so they're lost when the server restarts. The store is a single file, `server/src/store/users.ts`, so swapping in a database later is contained.
- There's a `.env` with a generated dev secret. `.env.example` shows the variables.

**Frontend (`client/`)**
- React and TypeScript on Vite, with React Router. The Vite dev server proxies `/api` to port 4000.
- Login and register forms validate with Zod before sending. Server responses are also parsed with Zod.
- The token is kept in `sessionStorage`. On load the app restores the user from `/me`. Any 401 on an authenticated request logs the user out.
- `/` is protected and redirects to `/login` when you're not signed in. After login you return to the page you came from.

**Run it**
```
cd server && npm run dev    # port 4000
cd client && npm run dev    # port 5173
```

- **Duplicated schemas:** the Zod schemas are duplicated between `client/src/schemas` and `server/src/schemas`. If they start to drift, a shared package would fix that.
- **Existing Python CLI:** the repo already contains the `actiontrack` Python CLI project. I left it untouched and added `client/`, `server/` and a short `WEB.md` next to it.
