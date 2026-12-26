"""Authentication and protected-route checks.

Run from the backend folder:  python test_auth.py
Uses its own database (test_auth.db) and never touches resume_scanner.db.
"""
import os

os.environ["DATABASE_URL"] = "sqlite:///./test_auth.db"
os.environ.setdefault("JWT_SECRET", "test-only-secret-with-at-least-32-characters")

if os.path.exists("test_auth.db"):
    os.remove("test_auth.db")

from fastapi.testclient import TestClient  # noqa: E402
from main import app  # noqa: E402

client = TestClient(app)
failures = 0


def check(condition, message):
    global failures
    print(("PASS  " if condition else "FAIL  ") + message)
    if not condition:
        failures += 1


ALICE = {"name": "Alice Tester", "email": "alice@example.com", "password": "password123"}
BOB = {"name": "Bob Tester", "email": "bob@example.com", "password": "password456"}

# Registration
r = client.post("/api/auth/register", json=ALICE)
check(r.status_code == 201 and "access_token" in r.json(), "register creates account and returns a token")
check(client.post("/api/auth/register", json=ALICE).status_code == 409, "duplicate email is rejected")
check(client.post("/api/auth/register", json={**BOB, "password": "short"}).status_code == 422, "short password is rejected")
check(client.post("/api/auth/register", json={**BOB, "email": "not-an-email"}).status_code == 400, "invalid email is rejected")

# Login
check(client.post("/api/auth/login", json={"email": ALICE["email"], "password": "wrong-password"}).status_code == 401,
      "wrong password is rejected")
r = client.post("/api/auth/login", json={"email": ALICE["email"], "password": ALICE["password"]})
check(r.status_code == 200, "login with correct password succeeds")
alice = {"Authorization": f"Bearer {r.json()['access_token']}"}

# Protected routes
check(client.get("/api/jobs").status_code == 401, "protected route rejects requests without a token")
check(client.get("/api/jobs", headers={"Authorization": "Bearer not.a.jwt"}).status_code == 401,
      "protected route rejects an invalid token")
check(client.get("/api/auth/me", headers=alice).json()["email"] == ALICE["email"], "/me returns the logged-in user")

# User-specific data
job = client.post("/api/jobs", headers=alice,
                  json={"title": "Software Developer", "required_skills": ["Python", "SQL"]}).json()
check("id" in job, "Alice can create a job description")

r = client.post("/api/auth/register", json=BOB)
bob = {"Authorization": f"Bearer {r.json()['access_token']}"}
check(client.get("/api/jobs", headers=bob).json() == [], "Bob sees no jobs from Alice")
check(client.get(f"/api/jobs/{job['id']}/ranking", headers=bob).status_code == 404,
      "Bob cannot read Alice's ranking")

# Existing upload behavior still works (bad file type is reported per file, request succeeds)
upload = client.post(f"/api/jobs/{job['id']}/resumes", headers=alice,
                     files={"files": ("notes.txt", b"hello", "text/plain")})
check(upload.status_code == 200 and upload.json()[0]["status"] == "error",
      "upload still validates file types per file")

check(client.get("/api/stats", headers=alice).json()["total_jobs"] == 1, "Alice's stats show her own job")
check(client.get("/api/stats", headers=bob).json()["total_jobs"] == 0, "Bob's stats are empty")

# Logout
check(client.post("/api/auth/logout").status_code == 200, "logout endpoint responds")

print("\nAll checks passed." if failures == 0 else f"\n{failures} check(s) failed.")
raise SystemExit(1 if failures else 0)
