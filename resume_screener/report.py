"""Candidate summary reports (console, Markdown and CSV)."""

from __future__ import annotations

import csv
from pathlib import Path

from .models import Candidate


def candidate_summary(candidate: Candidate) -> str:
    """Return a human-readable summary for one candidate."""
    years = (
        f"{candidate.years_experience:g} yr"
        f"{'' if candidate.years_experience == 1 else 's'}"
        if candidate.years_experience is not None
        else "n/a"
    )
    lines = [
        f"#{candidate.rank}  {candidate.name}  -  match {candidate.score * 100:.1f}%",
        f"    File: {candidate.filename} | Email: {candidate.email or 'n/a'} | Experience: {years}",
        f"    Skills detected ({len(candidate.skills)}): {', '.join(candidate.skills[:10]) or 'none'}",
        f"    Matched required skills ({len(candidate.matched_skills)}): "
        f"{', '.join(candidate.matched_skills) or '-'}",
        f"    Missing required skills ({len(candidate.missing_skills)}): "
        f"{', '.join(candidate.missing_skills) or '-'}",
        f"    Bonus (nice-to-have) skills: {', '.join(candidate.matched_preferred) or '-'}",
        f"    Education: {candidate.education[0] if candidate.education else 'n/a'}",
    ]
    return "\n".join(lines)


def to_markdown(candidates: list[Candidate], job_title: str = "Job") -> str:
    out = [
        f"# Candidate Ranking Report: {job_title}",
        "",
        "| Rank | Candidate | Score | Text sim. | Skill coverage | Experience | Matched | Missing |",
        "| ---: | --- | ---: | ---: | ---: | ---: | --- | --- |",
    ]
    for candidate in candidates:
        years = (
            f"{candidate.years_experience:g}"
            if candidate.years_experience is not None
            else "-"
        )
        out.append(
            f"| {candidate.rank} | {candidate.name} | {candidate.score * 100:.1f}% | "
            f"{candidate.text_similarity * 100:.0f}% | {candidate.skill_coverage * 100:.0f}% | "
            f"{years} | {', '.join(candidate.matched_skills) or '-'} | "
            f"{', '.join(candidate.missing_skills) or '-'} |"
        )
    out += ["", "## Candidate summaries", ""]
    for candidate in candidates:
        out += ["```text", candidate_summary(candidate), "```", ""]
    return "\n".join(out)


def write_csv(candidates: list[Candidate], path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = [candidate.to_row() for candidate in candidates]
    fieldnames = list(rows[0]) if rows else ["rank"]
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return path
