"""SQLAlchemy engine and session setup (SQLite by default)."""
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import declarative_base, sessionmaker

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./resume_scanner.db")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False)
Base = declarative_base()


def get_db():
    """FastAPI dependency: one database session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def ensure_schema():
    """Adds columns introduced after the first database version.
    SQLite cannot add a column through create_all, so this runs a small ALTER TABLE once.
    Rows created before accounts existed get user_id NULL and are not visible to any account."""
    inspector = inspect(engine)
    if "job_descriptions" not in inspector.get_table_names():
        return
    columns = {c["name"] for c in inspector.get_columns("job_descriptions")}
    if "user_id" not in columns:
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE job_descriptions ADD COLUMN user_id INTEGER REFERENCES users(id)"))
