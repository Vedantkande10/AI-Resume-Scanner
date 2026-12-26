"""
Pure Python TF-IDF implementation for semantic similarity matching.
No external C extensions required - works with standard library only.
"""
import re
import math
from collections import Counter
from typing import List, Dict, Tuple


def tokenize(text: str) -> List[str]:
    """Simple tokenizer: lowercase, split on non-alphanumeric, filter short tokens."""
    text = text.lower()
    tokens = re.findall(r'\b[a-z0-9][a-z0-9+\-#]{1,}\b', text)
    stopwords = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'been',
        'be', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
        'could', 'should', 'may', 'might', 'must', 'can', 'this', 'that',
        'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they',
        'my', 'your', 'his', 'her', 'its', 'our', 'their', 'me', 'him',
        'us', 'them', 'what', 'which', 'who', 'whom', 'whose', 'where',
        'when', 'why', 'how', 'all', 'each', 'few', 'more', 'most',
        'other', 'some', 'such', 'no', 'nor', 'not', 'only', 'own',
        'same', 'so', 'than', 'too', 'very', 'just', 'now', 'then',
        'also', 'well', 'even', 'back', 'here', 'there', 'where'
    }
    return [t for t in tokens if t not in stopwords and len(t) > 1]


class PurePythonTFIDF:
    """TF-IDF vectorizer implemented in pure Python."""

    def __init__(self):
        self.vocabulary: Dict[str, int] = {}
        self.idf: Dict[str, float] = {}
        self.doc_count = 0

    def fit(self, documents: List[str]) -> 'PurePythonTFIDF':
        """Learn vocabulary and IDF from documents."""
        self.doc_count = len(documents)
        df = Counter()

        for doc in documents:
            tokens = set(tokenize(doc))
            for token in tokens:
                df[token] += 1

        self.vocabulary = {token: idx for idx, token in enumerate(sorted(df.keys()))}
        self.idf = {
            token: math.log(self.doc_count / (freq + 1)) + 1
            for token, freq in df.items()
        }
        return self

    def transform(self, documents: List[str]) -> List[Dict[int, float]]:
        """Transform documents to TF-IDF vectors (sparse dict format)."""
        vectors = []
        for doc in documents:
            tokens = tokenize(doc)
            tf = Counter(tokens)
            max_tf = max(tf.values()) if tf else 1

            vec = {}
            for token, count in tf.items():
                if token in self.vocabulary:
                    tf_norm = count / max_tf
                    tfidf = tf_norm * self.idf[token]
                    vec[self.vocabulary[token]] = tfidf
            vectors.append(vec)
        return vectors

    def fit_transform(self, documents: List[str]) -> List[Dict[int, float]]:
        """Fit and transform in one step."""
        return self.fit(documents).transform(documents)


def cosine_similarity(vec1: Dict[int, float], vec2: Dict[int, float]) -> float:
    """Compute cosine similarity between two sparse vectors."""
    if not vec1 or not vec2:
        return 0.0

    dot_product = sum(vec1.get(k, 0) * vec2.get(k, 0) for k in set(vec1) & set(vec2))
    norm1 = math.sqrt(sum(v * v for v in vec1.values()))
    norm2 = math.sqrt(sum(v * v for v in vec2.values()))

    if norm1 == 0 or norm2 == 0:
        return 0.0
    return dot_product / (norm1 * norm2)


def compute_semantic_similarity(job_text: str, resume_text: str) -> float:
    """
    Compute semantic similarity between job description and resume using TF-IDF.
    Returns a score from 0.0 to 1.0.
    """
    tfidf = PurePythonTFIDF()
    vectors = tfidf.fit_transform([job_text, resume_text])
    if len(vectors) >= 2:
        return cosine_similarity(vectors[0], vectors[1])
    return 0.0


def extract_keywords(text: str, top_n: int = 20) -> List[Tuple[str, float]]:
    """Extract top TF-IDF keywords from a single document."""
    tfidf = PurePythonTFIDF()
    vectors = tfidf.fit_transform([text])
    if not vectors:
        return []

    vec = vectors[0]
    sorted_items = sorted(vec.items(), key=lambda x: x[1], reverse=True)
    reverse_vocab = {v: k for k, v in tfidf.vocabulary.items()}
    return [(reverse_vocab[idx], score) for idx, score in sorted_items[:top_n]]


def semantic_skill_match(job_skills: List[str], resume_skills: List[str],
                         job_text: str, resume_text: str) -> Dict:
    """
    Enhanced skill matching using semantic similarity.
    Returns detailed matching information.
    """
    job_skills_lower = [s.lower().strip() for s in job_skills]
    resume_skills_lower = [s.lower().strip() for s in resume_skills]

    # Exact matches
    matched = [s for s in job_skills_lower if s in resume_skills_lower]
    missing = [s for s in job_skills_lower if s not in resume_skills_lower]

    # Semantic matches for missing skills (fuzzy matching)
    semantic_matched = []
    for missing_skill in missing[:]:
        for resume_skill in resume_skills_lower:
            if missing_skill != resume_skill:
                # Check if they share significant substrings
                if (missing_skill in resume_skill or resume_skill in missing_skill) and len(missing_skill) > 3:
                    semantic_matched.append({
                        'required': missing_skill,
                        'found': resume_skill,
                        'type': 'semantic'
                    })
                    if missing_skill in missing:
                        missing.remove(missing_skill)
                    break

    return {
        'exact_matched': matched,
        'semantic_matched': semantic_matched,
        'missing': missing,
        'total_required': len(job_skills_lower),
        'total_matched': len(matched) + len(semantic_matched)
    }