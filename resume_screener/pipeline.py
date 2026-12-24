"""End-to-end screening pipeline."""

from __future__ import annotations

import re
from pathlib import Path

from .models import Candidate
from .parser import ResumeParseError, read_bytes, read_resume
from .scoring import combine, tfidf_similarity, weighted_coverage
from .sections import estimate_years_experience, extract_email, extract_name, split_sections
from .skills import extract_skills

_MIN_YEARS_RE = re.compile(r"(\d{1,2})\+?\s*(?:years?|yrs?)", re.IGNORECASE)
_PREFERRED_SPLIT_RE = re.compile(r"^.*\b(nice to have|preferred|bonus|good to have|plus)\b.*$", re.IGNORECASE | re.MULTILINE)


def split_job_description(jd: str) -> tuple[str, str]:
    """Split a JD into (required text, preferred text) at a 'nice to have' style line."""
    match = _PREFERRED_SPLIT_RE.search(jd)
    if not match:
        return jd, ""
    return jd[: match.start()], jd[match.start():]


def build_candidate(filename: str, text: str) -> Candidate:
    """Turn raw resume text into a Candidate with extracted fields."""
    sections = split_sections(text)
    skills = extract_skills(text)
    return Candidate(
        filename=filename,
        name=extract_name(text),
        email=extract_email(text),
        skills=skills,
        education=sections["education"],
        experience=sections["experience"],
        years_experience=estimate_years_experience(text, sections["experience"]),
        raw_text=text,
    )


def screen_texts(job_description: str, resumes: dict[str, str]) -> list[Candidate]:
    """Rank in-memory resumes (filename -> text) against a job description."""
    required_text, preferred_text = split_job_description(job_description)
    required = extract_skills(required_text)
    preferred = [s for s in extract_skills(preferred_text) if s not in required]
    min_years_match = _MIN_YEARS_RE.search(job_description)
    min_years = float(min_years_match.group(1)) if min_years_match else None

    candidates = [build_candidate(name, text) for name, text in resumes.items()]
    similarities = tfidf_similarity(job_description, [c.raw_text for c in candidates])

    for cand, sim in zip(candidates, similarities):
        cand.text_similarity = sim
        cand.skill_coverage, cand.matched_skills, cand.missing_skills, cand.matched_preferred = weighted_coverage(
            required, preferred, cand.skills
        )
        cand.score = combine(
            sim,
            cand.skill_coverage,
            cand.years_experience,
            min_years,
        )

    candidates.sort(key=lambda c: c.score, reverse=True)
    for i, cand in enumerate(candidates, start=1):
        cand.rank = i
    return candidates


def _unique_filename(filename: str, used: set[str]) -> str:
    """Keep same-named uploads distinct in the filename-keyed screening map."""
    candidate = filename
    path = Path(filename)
    suffix = 2
    while candidate in used:
        candidate = f"{path.stem} ({suffix}){path.suffix}"
        suffix += 1
    used.add(candidate)
    return candidate


def screen_resumes(
    job_description: str,
    resume_paths: list[str | Path],
) -> tuple[list[Candidate], dict[str, str]]:
    """Read resume files from disk and rank them.

    Returns the ranked candidates and a dict of files that failed to parse.
    """
    texts: dict[str, str] = {}
    errors: dict[str, str] = {}
    used_names: set[str] = set()
    for path in map(Path, resume_paths):
        filename = _unique_filename(path.name, used_names)
        try:
            texts[filename] = read_resume(path)
        except ResumeParseError as exc:
            errors[filename] = str(exc)
    return screen_texts(job_description, texts), errors


def screen_uploads(
    job_description: str,
    uploads: list[tuple[str, bytes]],
) -> tuple[list[Candidate], dict[str, str]]:
    """Same as screen_resumes but for in-memory uploads (web UI)."""
    texts: dict[str, str] = {}
    errors: dict[str, str] = {}
    used_names: set[str] = set()
    for filename, data in uploads:
        filename = _unique_filename(filename, used_names)
        try:
            texts[filename] = read_bytes(filename, data)
        except ResumeParseError as exc:
            errors[filename] = str(exc)
    return screen_texts(job_description, texts), errors
