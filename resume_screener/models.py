"""Data structures shared across the package."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Candidate:
    """Everything we know about one screened resume."""

    filename: str
    name: str = "Unknown"
    email: str = ""
    skills: list[str] = field(default_factory=list)
    education: list[str] = field(default_factory=list)
    experience: list[str] = field(default_factory=list)
    years_experience: float | None = None
    matched_skills: list[str] = field(default_factory=list)
    missing_skills: list[str] = field(default_factory=list)
    matched_preferred: list[str] = field(default_factory=list)
    text_similarity: float = 0.0
    skill_coverage: float = 0.0
    score: float = 0.0
    rank: int = 0
    raw_text: str = ""

    def to_row(self) -> dict:
        """Flat dict used for CSV export and tables."""
        return {
            "rank": self.rank,
            "name": self.name,
            "file": self.filename,
            "email": self.email,
            "match_score": round(self.score * 100, 1),
            "text_similarity": round(self.text_similarity * 100, 1),
            "skill_coverage": round(self.skill_coverage * 100, 1),
            "years_experience": self.years_experience if self.years_experience is not None else "",
            "skills": ", ".join(self.skills),
            "education": ", ".join(self.education),
            "matched_skills": ", ".join(self.matched_skills),
            "missing_skills": ", ".join(self.missing_skills),
            "bonus_skills": ", ".join(self.matched_preferred),
        }
