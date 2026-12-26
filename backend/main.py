"""AI Resume Scanner: FastAPI backend. Data endpoints require a JWT and only return the logged-in user's data."""
import json
from typing import List, Optional

from fastapi import Depends, FastAPI, File, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from database import Base, engine, ensure_schema, get_db
from models import Candidate, JobDescription, User
from auth import get_current_user, router as auth_router
from extractor import extract_text, parse_resume
from scoring import compute_scores

Base.metadata.create_all(bind=engine)
ensure_schema()

MAX_FILE_BYTES = 5 * 1024 * 1024
ALLOWED_EXTENSIONS = (".pdf", ".docx")

app = FastAPI(title="AI Resume Scanner API", version="0.2.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174"],  # Vite dev server
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth_router)


# ---------- helpers ----------
def split_csv(value: str | None) -> list[str]:
    return [v.strip() for v in (value or "").split(",") if v.strip()]


def job_to_dict(job: JobDescription) -> dict:
    return {
        "id": job.id,
        "title": job.title,
        "company": job.company,
        "description": job.description,
        "required_skills": split_csv(job.required_skills),
        "preferred_skills": split_csv(job.preferred_skills),
        "min_experience": job.min_experience,
        "education_requirement": job.education_requirement,
        "candidate_count": len(job.candidates),
    }


def candidate_to_dict(c: Candidate, full: bool = False) -> dict:
    data = {
        "id": c.id,
        "job_id": c.job_id,
        "filename": c.filename,
        "name": c.name,
        "email": c.email,
        "phone": c.phone,
        "education": c.education,
        "skills": split_csv(c.skills),
        "certifications": c.certifications,
        "projects_count": c.projects_count,
        "years_experience": c.years_experience,
        "overall_score": c.overall_score,
        "status": c.status,
        "uploaded_at": c.uploaded_at.isoformat(),
        "analysis": json.loads(c.breakdown or "{}"),
    }
    if full:
        data["raw_text"] = c.raw_text
    return data


def get_job_or_404(db: Session, job_id: int, user: User) -> JobDescription:
    # Another user's job returns 404 (not 403) so its existence is not revealed.
    job = db.query(JobDescription).filter(JobDescription.id == job_id, JobDescription.user_id == user.id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job description not found")
    return job


def get_candidate_or_404(db: Session, candidate_id: int, user: User) -> Candidate:
    candidate = (
        db.query(Candidate)
        .join(JobDescription, Candidate.job_id == JobDescription.id)
        .filter(Candidate.id == candidate_id, JobDescription.user_id == user.id)
        .first()
    )
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return candidate


# ---------- request schemas ----------
class JobIn(BaseModel):
    title: str = Field(min_length=2, max_length=150)
    company: str = Field(default="", max_length=150)
    description: str = ""
    required_skills: List[str] = []
    preferred_skills: List[str] = []
    min_experience: float = Field(default=0, ge=0, le=50)
    education_requirement: str = Field(default="", max_length=100)


class StatusIn(BaseModel):
    status: str = Field(pattern="^(new|shortlisted|rejected)$")


# ---------- job descriptions ----------
@app.post("/api/jobs", status_code=201)
def create_job(data: JobIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    job = JobDescription(
        user_id=user.id,
        title=data.title.strip(),
        company=data.company.strip(),
        description=data.description,
        required_skills=",".join(s.strip() for s in data.required_skills if s.strip()),
        preferred_skills=",".join(s.strip() for s in data.preferred_skills if s.strip()),
        min_experience=data.min_experience,
        education_requirement=data.education_requirement.strip(),
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job_to_dict(job)


@app.get("/api/jobs")
def list_jobs(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    jobs = (
        db.query(JobDescription)
        .filter(JobDescription.user_id == user.id)
        .order_by(JobDescription.id.desc())
        .all()
    )
    return [job_to_dict(j) for j in jobs]


@app.delete("/api/jobs/{job_id}")
def delete_job(job_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    job = get_job_or_404(db, job_id, user)
    db.delete(job)  # also deletes its candidates (cascade)
    db.commit()
    return {"deleted": job_id}


# ---------- resume upload and analysis ----------
@app.post("/api/jobs/{job_id}/resumes")
async def upload_resumes(
    job_id: int,
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Each file is processed on its own, so one bad file does not stop the batch."""
    job = get_job_or_404(db, job_id, user)
    required = split_csv(job.required_skills)
    preferred = split_csv(job.preferred_skills)
    results = []

    for upload in files:
        filename = upload.filename or "unnamed"
        try:
            if not filename.lower().endswith(ALLOWED_EXTENSIONS):
                raise ValueError("Only PDF and DOCX files are allowed")
            content = await upload.read()
            if not content:
                raise ValueError("File is empty")
            if len(content) > MAX_FILE_BYTES:
                raise ValueError("File is larger than 5 MB")

            text = extract_text(filename, content)
            if not text.strip():
                raise ValueError("No readable text found (scanned images are not supported yet)")

            parsed = parse_resume(text)
            scores = compute_scores(text, parsed, required, preferred,
                                    job.min_experience, job.education_requirement)
            candidate = Candidate(
                job_id=job.id,
                filename=filename,
                name=parsed["name"],
                email=parsed["email"],
                phone=parsed["phone"],
                education="; ".join(parsed["education"]),
                skills=",".join(parsed["skills"]),
                certifications="; ".join(parsed["certifications"]),
                projects_count=parsed["projects_count"],
                years_experience=parsed["years_experience"],
                overall_score=scores["overall"],
                breakdown=json.dumps(scores),
                raw_text=text,
            )
            db.add(candidate)
            db.commit()
            db.refresh(candidate)
            results.append({"filename": filename, "status": "ok", "candidate": candidate_to_dict(candidate)})
        except Exception as exc:  # isolate failures per file
            db.rollback()
            results.append({"filename": filename, "status": "error", "error": str(exc)})

    return results


# ---------- ranking and candidates ----------
@app.get("/api/jobs/{job_id}/ranking")
def ranking(
    job_id: int,
    min_score: float = Query(0, ge=0, le=100),
    skill: Optional[str] = None,
    sort_by: str = Query("score", pattern="^(score|experience)$"),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    get_job_or_404(db, job_id, user)
    candidates = (
        db.query(Candidate)
        .filter(Candidate.job_id == job_id, Candidate.overall_score >= min_score)
        .all()
    )
    if skill:
        wanted = skill.strip().lower()
        candidates = [c for c in candidates if wanted in [s.lower() for s in split_csv(c.skills)]]

    key = (lambda c: c.years_experience) if sort_by == "experience" else (lambda c: c.overall_score)
    candidates.sort(key=key, reverse=True)
    return [{"rank": i, **candidate_to_dict(c)} for i, c in enumerate(candidates, start=1)]


@app.get("/api/candidates/{candidate_id}")
def get_candidate(candidate_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return candidate_to_dict(get_candidate_or_404(db, candidate_id, user), full=True)


@app.patch("/api/candidates/{candidate_id}/status")
def update_status(
    candidate_id: int,
    data: StatusIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    candidate = get_candidate_or_404(db, candidate_id, user)
    candidate.status = data.status
    db.commit()
    return candidate_to_dict(candidate)


@app.delete("/api/candidates/{candidate_id}")
def delete_candidate(candidate_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Removes the candidate and its stored resume text."""
    candidate = get_candidate_or_404(db, candidate_id, user)
    db.delete(candidate)
    db.commit()
    return {"deleted": candidate_id}


# ---------- dashboard ----------
@app.get("/api/stats")
def stats(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    candidates = (
        db.query(Candidate)
        .join(JobDescription, Candidate.job_id == JobDescription.id)
        .filter(JobDescription.user_id == user.id)
        .all()
    )
    scores = [c.overall_score for c in candidates]
    buckets = {"0-49": 0, "50-69": 0, "70-84": 0, "85-100": 0}
    for s in scores:
        if s >= 85:
            buckets["85-100"] += 1
        elif s >= 70:
            buckets["70-84"] += 1
        elif s >= 50:
            buckets["50-69"] += 1
        else:
            buckets["0-49"] += 1
    return {
        "total_jobs": db.query(JobDescription).filter(JobDescription.user_id == user.id).count(),
        "total_candidates": len(candidates),
        "average_score": round(sum(scores) / len(scores), 1) if scores else 0,
        "shortlisted": sum(1 for c in candidates if c.status == "shortlisted"),
        "score_distribution": buckets,
    }
