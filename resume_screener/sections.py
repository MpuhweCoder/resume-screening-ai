"""Heuristic extraction of name, contact info, sections and years of experience."""

from __future__ import annotations

import re
from datetime import date

SECTION_ALIASES = {
    "skills": ("skills", "technical skills", "core competencies", "key skills", "technologies"),
    "education": ("education", "academic background", "qualifications", "academics"),
    "experience": ("experience", "work experience", "professional experience", "employment history", "work history"),
}
_ALL_HEADINGS = {h for names in SECTION_ALIASES.values() for h in names} | {
    "summary",
    "profile",
    "objective",
    "projects",
    "certifications",
    "certificates",
    "awards",
    "languages",
    "interests",
    "publications",
    "references",
}
_EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
_YEAR_RANGE_RE = re.compile(r"((?:19|20)\d{2})\s*[-–—to]+\s*((?:19|20)\d{2}|present|current|now)", re.IGNORECASE)
_YEARS_STATED_RE = re.compile(
    r"(\d{1,2})\+?\s*(?:years?|yrs?)(?:\s+of\s+(?:professional\s+)?experience|\s+experience)",
    re.IGNORECASE,
)
_PERSONAL_FIELD_LINE_RE = re.compile(
    r"^\s*(?:age|date of birth|dob|gender|sex|race|ethnicity|nationality|citizenship|"
    r"marital status|religion|disability|veteran status|pronouns?)\s*[:\-]",
    re.IGNORECASE,
)


def _is_heading(line: str) -> str | None:
    cleaned = re.sub(r"[^a-z ]", "", line.lower()).strip()
    return cleaned if cleaned in _ALL_HEADINGS else None


def split_sections(text: str) -> dict[str, list[str]]:
    """Group resume lines under skills / education / experience headings."""
    sections: dict[str, list[str]] = {k: [] for k in SECTION_ALIASES}
    current = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        heading = _is_heading(line)
        if heading:
            current = next((k for k, names in SECTION_ALIASES.items() if heading in names), None)
            continue
        if current:
            sections[current].append(line.lstrip("-•* ").strip())
    return sections


def extract_name(text: str) -> str:
    """Use the first short non-contact line as the candidate's name."""
    for line in text.splitlines()[:6]:
        line = line.strip()
        if not line or "@" in line or any(ch.isdigit() for ch in line) or _is_heading(line):
            continue
        if 1 < len(line.split()) <= 4:
            return line.title() if line.isupper() else line
    return "Unknown"


def extract_email(text: str) -> str:
    match = _EMAIL_RE.search(text)
    return match.group(0) if match else ""


def estimate_years_experience(text: str, experience_lines: list[str] | None = None) -> float | None:
    """Estimate total experience from date ranges, else from a stated "N years" phrase."""
    source_lines = experience_lines if experience_lines is not None else text.splitlines()
    source = "\n".join(line for line in source_lines if not _PERSONAL_FIELD_LINE_RE.match(line))
    today_year = date.today().year
    spans = []
    for start, end in _YEAR_RANGE_RE.findall(source):
        s = int(start)
        e = today_year if end.lower() in {"present", "current", "now"} else int(end)
        if e >= s:
            spans.append((s, e))
    if spans:
        # merge overlapping ranges so concurrent jobs are not double-counted
        spans.sort()
        merged = [list(spans[0])]
        for s, e in spans[1:]:
            if s <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], e)
            else:
                merged.append([s, e])
        return float(sum(e - s for s, e in merged))
    stated_source = source or "\n".join(
        line for line in text.splitlines() if not _PERSONAL_FIELD_LINE_RE.match(line)
    )
    stated = _YEARS_STATED_RE.search(stated_source)
    return float(stated.group(1)) if stated else None
