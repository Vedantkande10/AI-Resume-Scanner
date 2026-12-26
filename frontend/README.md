# AI Resume Scanner: Frontend

## Setup

Start the backend first (from `../backend`) with `uvicorn main:app --reload`. Make sure its `.env` has a `JWT_SECRET`.

Then in this folder:

```bash
npm install
cp .env.example .env
npm run dev
```

Open http://localhost:5173, create an account, and start using the app.

## Authentication

- Register and sign in use the backend's `/api/auth` endpoints.
- The JWT is stored in localStorage and sent with every API request.
- If the backend rejects the token (expired or invalid), the app clears the session and returns to the login page.
- Logout clears the token in the browser.

## Notes

- AI recommendations are shown as unavailable, because the backend has no LLM layer yet.
- Analysis History is covered by the per-job table on the Candidate Ranking page.
