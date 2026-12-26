"""Enhanced scoring with semantic similarity (TF-IDF) and rule-based components.
Weights configurable through SCORING_WEIGHTS in .env.
"""
import json
import os

from dotenv import load_dotenv

from extractor import contains_term, degree_level
from semantic_matching import compute_semantic_similarity, semantic_skill_match

load_dotenv()

DEFAULT_WEIGHTS = {
    "skills": 35,
    "experience": 20,
    "education": 15,
    "projects": 10,
    "certifications": 10,
    "semantic": 10
}


def load_weights() -> dict:
    weights = dict(DEFAULT_WEIGHTS)
    try:
        overrides = json.loads(os.getenv("SCORING_WEIGHTS", "{}"))
        weights.update({k: float(v) for k, v in overrides.items() if k in weights})
    except (json.JSONDecodeError, ValueError, AttributeError):
        pass
    return weights


WEIGHTS = load_weights()


def _ratio(found: int, total: int) -> float:
    return found / total if total else 1.0


def compute_scores(text: str, parsed: dict, required: list[str], preferred: list[str],
                   min_exp: float, edu_req: str) -> dict:
    low = text.lower()

    # Enhanced skill matching with semantic similarity
    skill_match = semantic_skill_match(required, parsed["skills"], low, low)
    matched = skill_match["exact_matched"]
    semantic_matched = skill_match["semantic_matched"]
    missing = skill_match["missing"]

    # Rule-based skill score (80% required, 20% preferred)
    matched_pref = [s for s in preferred if contains_term(s, low)]
    req_ratio = _ratio(len(matched), len(required))
    pref_ratio = _ratio(len(matched_pref), len(preferred)) if preferred else 1.0
    skills = (0.8 * req_ratio + 0.2 * pref_ratio) if preferred else req_ratio

    # Semantic similarity score (0-1)
    job_text_for_semantic = " ".join(required + preferred)
    semantic_score = compute_semantic_similarity(job_text_for_semantic, text)

    # Experience: years found in resume / required minimum, capped at 1
    years = parsed["years_experience"]
    experience = min(1.0, years / min_exp) if min_exp > 0 else 1.0

    # Education: full credit if degree meets requirement, partial otherwise
    need, have = degree_level(edu_req), degree_level(" ".join(parsed["education"]))
    education = 1.0 if need == 0 or have >= need else have / need

    # Projects and certifications: count-based, capped
    projects = min(1.0, parsed["projects_count"] / 3)
    certifications = min(1.0, len(parsed["certifications"]) / 2)

    components = {
        "skills": skills,
        "experience": experience,
        "education": education,
        "projects": projects,
        "certifications": certifications,
        "semantic": semantic_score,
    }
    total_weight = sum(WEIGHTS[k] for k in components) or 1
    overall = sum(components[k] * WEIGHTS[k] for k in components) / total_weight * 100

    # Build strengths list
    strengths = [f"Has required skill: {s}" for s in matched]
    for sm in semantic_matched:
        strengths.append(f"Related skill match: {sm['found']} ~ {sm['required']}")
    if min_exp > 0 and years >= min_exp:
        strengths.append(f"{years:g} years of experience meets the {min_exp:g}-year minimum")
    if need and education >= 1:
        strengths.append("Meets the education requirement")
    if semantic_score > 0.5:
        strengths.append(f"Good semantic alignment with job requirements ({semantic_score:.0%})")

    return {
        "overall": round(overall, 1),
        "components": {k: round(v * 100, 1) for k, v in components.items()},
        "matched_skills": matched,
        "semantic_matched_skills": [f"{sm['found']} ~ {sm['required']}" for sm in semantic_matched],
        "missing_skills": missing,
        "strengths": strengths,
        "method": "Hybrid: Rule-based weighted scoring + TF-IDF semantic similarity. No LLM-generated values.",
        "weights": WEIGHTS,
    }