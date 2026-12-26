# AI Resume Scanner: Backend

FastAPI backend with JWT authentication. Each user only sees their own job descriptions, resumes, candidates, and statistics.

## Setup (Python 3.10+)

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp ../.env.example .env         # Windows: copy ..\.env.example .env
```

Open `.env` and set `JWT_SECRET`. Generate a value with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

The server refuses to start if `JWT_SECRET` is missing or shorter than 32 characters.

Run the server:

```bash
uvicorn main:app --reload
```

Interactive API docs: http://127.0.0.1:8000/docs (use the **Authorize** button and paste your token).

## Upgrading an Existing Database

Earlier versions had no accounts. On first start, the server adds a `user_id` column to `job_descriptions`. Jobs and resumes created before this change have no owner, so no account can see them. For a clean start, delete `resume_scanner.db` before running the server.

## Authentication

- Passwords are hashed with **bcrypt**. The plain password is never stored.
- Login returns a **JWT** (HS256, signed with `JWT_SECRET`) that expires after `JWT_EXPIRE_MINUTES`.
- Send it on every protected request as `Authorization: Bearer <token>`.
- Missing, invalid, or expired tokens return `401`. Another user's records return `404`.
- **Logout** is client-side: the frontend deletes its token. JWTs are stateless, so a copied token stays valid until it expires. Shorten `JWT_EXPIRE_MINUTES` if that matters for your demo.

## API Endpoints

Auth endpoints:

| Method | Path | Auth | Purpose |
|---|---|---|---|
| POST | /api/auth/register | none | Create account (`name`, `email`, `password`). Returns token and user |
| POST | /api/auth/login | none | Log in (`email`, `password`). Returns token and user |
| GET | /api/auth/me | token | Current user |
| POST | /api/auth/logout | none | Tells the client to discard its token |

Data endpoints (all require a token):

| Method | Path | Purpose |
|---|---|---|
| POST | /api/jobs | Create a job description |
| GET | /api/jobs | List your job descriptions |
| DELETE | /api/jobs/{job_id} | Delete a job and its candidates |
| POST | /api/jobs/{job_id}/resumes | Upload PDF/DOCX resumes (multipart field `files`) |
| GET | /api/jobs/{job_id}/ranking | Ranked candidates. Query: `min_score`, `skill`, `sort_by=score\|experience` |
| GET | /api/candidates/{id} | Full candidate profile |
| PATCH | /api/candidates/{id}/status | Set `new`, `shortlisted`, or `rejected` |
| DELETE | /api/candidates/{id} | Delete a candidate and its stored resume text |
| GET | /api/stats | Dashboard counts, average score, distribution |

## How the Score Works

Each component is a fraction from 0 to 1, multiplied by 100. The overall score is the weighted average.

- **Skills:** 80% share of required skills found in the resume, plus 20% share of preferred skills.
- **Experience:** years found in the resume divided by the required minimum, capped at 1.
- **Education:** full credit if the degree meets the requirement, partial otherwise.
- **Projects:** project mentions, capped at 3.
- **Certifications:** certification lines, capped at 2.

Default weights: skills 40, experience 25, education 15, projects 10, certifications 10. Change them with `SCORING_WEIGHTS` in `.env`. The score is rule-based and deterministic. It is not AI-generated.

## Testing

Run the automated checks from the `backend` folder:

```bash
python test_auth.py
```

The script registers two users, checks login success and failure, confirms protected routes reject missing or invalid tokens, confirms users cannot see each other's data, and confirms the upload endpoint still reports bad file types per file. It uses `test_auth.db`, so your real data is untouched.

To test by hand, use `/docs`:
1. `POST /api/auth/register` with a name, email, and password of at least 8 characters.
2. Copy `access_token` from the response.
3. Click **Authorize** and paste the token.
4. Call any data endpoint. It should now succeed.

## Known Limitations

- No password reset or email verification.
- Logout cannot revoke a token before it expires.
- Scanned (image-only) PDFs are rejected because OCR is not included.
- Uploaded files are not saved to disk. Only extracted text is stored.
- Years of experience are read from phrases like "3 years", so the largest figure is used rather than a total across jobs.

## Planned Next Steps

- Gemini-generated strengths, gaps, and recommendations, clearly labelled as AI output
- Sentence-transformer or TF-IDF semantic similarity
- Separate Resumes, Skills, and ShortlistedCandidates tables
