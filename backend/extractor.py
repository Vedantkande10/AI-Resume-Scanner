"""Resume text extraction (PDF/DOCX) and rule-based field parsing."""
import re
from io import BytesIO

from docx import Document
from PyPDF2 import PdfReader

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE_RE = re.compile(r"\+?\d[\d\s()\-]{8,}\d")
EXP_RE = re.compile(r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)\b", re.IGNORECASE)

SKILL_VOCAB = [
    "python", "java", "javascript", "typescript", "c++", "c#", "html", "css",
    "react", "angular", "vue", "node.js", "express", "django", "flask", "fastapi",
    "sql", "mysql", "postgresql", "sqlite", "mongodb", "git", "github", "docker",
    "kubernetes", "aws", "azure", "linux", "rest api", "graphql", "machine learning",
    "deep learning", "nlp", "tensorflow", "pytorch", "pandas", "numpy", "scikit-learn",
    "tailwind", "bootstrap", "excel", "power bi", "tableau", "figma",
]

# (level, keywords). Checked from highest level to lowest.
DEGREE_LEVELS = [
    (4, ["ph.d", "phd", "doctorate"]),
    (3, ["master", "m.tech", "mtech", "m.e.", "mca", "m.sc", "msc", "mba"]),
    (2, ["bachelor", "b.tech", "btech", "b.e.", "bca", "b.sc", "bsc"]),
    (1, ["diploma"]),
]
ALL_DEGREE_KEYS = [k for _, keys in DEGREE_LEVELS for k in keys] + ["hsc", "ssc", "12th", "10th"]


def contains_term(term: str, text_lower: str) -> bool:
    """Whole-word, case-insensitive match, so 'java' does not match 'javascript'."""
    pattern = rf"(?<![a-z0-9]){re.escape(term.lower().strip())}(?![a-z0-9])"
    return re.search(pattern, text_lower) is not None


def degree_level(text: str) -> int:
    """Return 0 (none) to 4 (PhD) for the highest degree mentioned in the text."""
    low = (text or "").lower()
    for level, keys in DEGREE_LEVELS:
        if any(k in low for k in keys):
            return level
    return 0


def extract_text(filename: str, content: bytes) -> str:
    name = filename.lower()
    if name.endswith(".pdf"):
        reader = PdfReader(BytesIO(content))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if name.endswith(".docx"):
        doc = Document(BytesIO(content))
        parts = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            for row in table.rows:
                parts.append(" ".join(cell.text for cell in row.cells))
        return "\n".join(parts)
    raise ValueError("Unsupported file type (use PDF or DOCX)")


def parse_resume(text: str) -> dict:
    """Objective extraction only: no scoring and no AI here."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    low = text.lower()

    email = EMAIL_RE.search(text)

    # Name heuristic: first short line near the top with no digits or symbols.
    name = ""
    for line in lines[:5]:
        if not re.search(r"[@\d|/]", line) and 2 <= len(line.split()) <= 4 and len(line) <= 40:
            name = line
            break

    phone = ""
    for match in PHONE_RE.findall(text):
        if 10 <= len(re.sub(r"\D", "", match)) <= 13:
            phone = match.strip()
            break

    years = [float(y) for y in EXP_RE.findall(text)]

    return {
        "name": name,
        "email": email.group(0) if email else "",
        "phone": phone,
        "education": [l for l in lines if any(k in l.lower() for k in ALL_DEGREE_KEYS)][:5],
        "certifications": [l for l in lines if "certif" in l.lower()][:5],
        "projects_count": len([l for l in lines if "project" in l.lower()]),
        "years_experience": max(years) if years else 0.0,
        "skills": [s for s in SKILL_VOCAB if contains_term(s, low)],
    }
