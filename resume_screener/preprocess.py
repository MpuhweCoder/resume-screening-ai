"""NLP preprocessing: tokenisation, stop-word removal and light lemmatisation."""

from __future__ import annotations

import re

from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

# Keep tokens that matter for tech skills: c++, c#, node.js, ci/cd, a/b.
_TOKEN_RE = re.compile(r"[a-z][a-z0-9+#./-]*[a-z0-9+#]|[a-z]")
_IRREGULAR = {
    "analyses": "analysis",
    "libraries": "library",
    "pipelines": "pipeline",
    "using": "use",
}


def lemmatize(token: str) -> str:
    """Tiny rule-based lemmatiser (plural / -ing / -ed) that leaves tech terms alone."""
    if token in _IRREGULAR:
        return _IRREGULAR[token]
    if len(token) <= 4 or any(c in token for c in "+#./"):
        return token
    if token.endswith(("sis", "us")):
        return token
    for suffix, repl in (("ies", "y"), ("ing", ""), ("ed", ""), ("s", "")):
        if token.endswith(suffix) and len(token) - len(suffix) >= 3 and not token.endswith("ss"):
            return token[: -len(suffix)] + repl
    return token


def tokenize(text: str) -> list[str]:
    return _TOKEN_RE.findall(text.lower())


def preprocess(text: str) -> str:
    """Tokenise, drop stop words, lemmatise and join back to a string."""
    tokens = [lemmatize(t) for t in tokenize(text) if t not in ENGLISH_STOP_WORDS]
    return " ".join(tokens)
