"""Relevance scoring: TF-IDF cosine similarity blended with skill coverage."""

from __future__ import annotations

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .preprocess import preprocess

# Final score = TEXT_WEIGHT * cosine similarity + SKILL_WEIGHT * required-skill coverage.
TEXT_WEIGHT = 0.4
SKILL_WEIGHT = 0.6


def tfidf_similarity(job_description: str, resumes: list[str]) -> list[float]:
    """Cosine similarity between the job description and each resume (0-1)."""
    if not resumes:
        return []
    docs = [preprocess(job_description)] + [preprocess(r) for r in resumes]
    if not any(docs):
        return [0.0] * len(resumes)
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
    matrix = vectorizer.fit_transform(docs)
    return [float(s) for s in cosine_similarity(matrix[0:1], matrix[1:])[0]]


def skill_coverage(required: list[str], candidate_skills: list[str]) -> tuple[float, list[str], list[str]]:
    """Fraction of required skills the candidate has, plus matched / missing lists."""
    required_set, have = set(required), set(candidate_skills)
    matched = sorted(required_set & have)
    missing = sorted(required_set - have)
    coverage = len(matched) / len(required_set) if required_set else 0.0
    return coverage, matched, missing


def weighted_coverage(
    required: list[str], preferred: list[str], candidate_skills: list[str]
) -> tuple[float, list[str], list[str], list[str]]:
    """Coverage where required skills count fully and preferred skills count half.

    Returns (coverage, matched_required, missing_required, matched_preferred).
    """
    have = set(candidate_skills)
    matched_req = sorted(set(required) & have)
    missing_req = sorted(set(required) - have)
    matched_pref = sorted(set(preferred) & have)
    total = len(required) + 0.5 * len(preferred)
    got = len(matched_req) + 0.5 * len(matched_pref)
    return (got / total if total else 0.0), matched_req, missing_req, matched_pref


def combine(
    text_similarity: float,
    coverage: float,
    years: float | None = None,
    min_years: float | None = None,
) -> float:
    """Blend the signals; apply a mild penalty if below the minimum years required."""
    score = TEXT_WEIGHT * text_similarity + SKILL_WEIGHT * coverage
    if min_years and years is not None and years < min_years:
        score *= 0.85 + 0.15 * (years / min_years)
    return max(0.0, min(1.0, score))
