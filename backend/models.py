"""Database tables: users, job descriptions, and the candidates parsed from uploaded resumes."""
from datetime import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)  # bcrypt hash, never the plain password
    created_at = Column(DateTime, default=datetime.utcnow)

    jobs = relationship("JobDescription", back_populates="owner", cascade="all, delete-orphan")


class JobDescription(Base):
    __tablename__ = "job_descriptions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    title = Column(String(150), nullable=False)
    company = Column(String(150), default="")
    description = Column(Text, default="")
    required_skills = Column(Text, default="")   # comma-separated
    preferred_skills = Column(Text, default="")  # comma-separated
    min_experience = Column(Float, default=0)    # years
    education_requirement = Column(String(100), default="")
    created_at = Column(DateTime, default=datetime.utcnow)

    owner = relationship("User", back_populates="jobs")
    candidates = relationship("Candidate", back_populates="job", cascade="all, delete-orphan")


class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("job_descriptions.id"), nullable=False)
    filename = Column(String(255), default="")
    name = Column(String(150), default="")
    email = Column(String(150), default="")
    phone = Column(String(50), default="")
    education = Column(Text, default="")
    skills = Column(Text, default="")            # comma-separated, extracted from resume
    certifications = Column(Text, default="")
    projects_count = Column(Integer, default=0)
    years_experience = Column(Float, default=0)
    overall_score = Column(Float, default=0)     # 0-100, used for ranking
    breakdown = Column(Text, default="{}")       # JSON: component scores, matched/missing skills
    status = Column(String(20), default="new")   # new | shortlisted | rejected
    raw_text = Column(Text, default="")          # extracted text only; uploaded files are not stored
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    job = relationship("JobDescription", back_populates="candidates")
