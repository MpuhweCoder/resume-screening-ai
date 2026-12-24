"""Skill extraction by taxonomy matching with word-boundary regexes."""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

DEFAULT_SKILLS_PATH = Path(__file__).resolve().parent.parent / "data" / "skills.json"

# Alternative spellings mapped to the canonical skill name.
ALIASES = {
    "nlp": "natural language processing",
    "sklearn": "scikit-learn",
    "scikit learn": "scikit-learn",
    "ml": "machine learning",
    "js": "javascript",
    "postgres": "postgresql",
    "huggingface": "hugging face",
    "powerbi": "power bi",
    "k8s": "kubernetes",
    "node": "node.js",
    "nodejs": "node.js",
    "restful api": "rest api",
    "ci cd": "ci/cd",
}


# Having the key skill implies the broader skill (e.g. PyTorch -> deep learning).
IMPLIES = {
    "tensorflow": ["deep learning", "machine learning"],
    "pytorch": ["deep learning", "machine learning"],
    "keras": ["deep learning", "machine learning"],
    "scikit-learn": ["machine learning"],
    "xgboost": ["machine learning"],
    "opencv": ["computer vision"],
    "tableau": ["data visualization"],
    "power bi": ["data visualization"],
    "matplotlib": ["data visualization"],
    "seaborn": ["data visualization"],
    "pandas": ["data analysis"],
    "spacy": ["natural language processing"],
    "nltk": ["natural language processing"],
    "hugging face": ["natural language processing", "deep learning"],
}


@lru_cache(maxsize=4)
def load_taxonomy(path: str | Path = DEFAULT_SKILLS_PATH) -> dict[str, list[str]]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _canonical(skill: str) -> str:
    return ALIASES.get(skill, skill)


def _pattern(term: str) -> re.Pattern:
    # (?<![\w+#]) / (?![\w+#]) act as word boundaries that also respect c++ and c#.
    return re.compile(rf"(?<![\w+#]){re.escape(term)}(?![\w+#])", re.IGNORECASE)


def extract_skills(text: str, taxonomy: dict[str, list[str]] | None = None) -> list[str]:
    """Return canonical skills found in `text` (sorted, de-duplicated).

    Single-letter skills such as ``r`` and ``go`` are only counted when they
    appear in a skills-like context to avoid false positives.
    """
    taxonomy = taxonomy or load_taxonomy()
    found: set[str] = set()
    terms = {s for group in taxonomy.values() for s in group} | set(ALIASES)
    for term in terms:
        if len(term) <= 2 and term.isalpha() and term not in {"r", "go", "ml", "js"}:
            continue
        if term in {"r", "go"}:
            # require a delimiter on both sides, e.g. "Python, R, SQL"
            if re.search(rf"(?:^|[,;|•\n]\s*){re.escape(term)}\s*(?=[,;|•\n]|$)", text, re.IGNORECASE | re.MULTILINE):
                found.add(term)
            continue
        if _pattern(term).search(text):
            found.add(_canonical(term))
    for skill in list(found):
        found.update(IMPLIES.get(skill, []))
    return sorted(found)


def skill_category(skill: str, taxonomy: dict[str, list[str]] | None = None) -> str:
    taxonomy = taxonomy or load_taxonomy()
    for category, skills in taxonomy.items():
        if skill in skills:
            return category
    return "other"
