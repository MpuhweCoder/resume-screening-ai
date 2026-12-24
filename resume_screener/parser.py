"""Read resumes from PDF or plain-text files."""

from __future__ import annotations

import io
from pathlib import Path

import pdfplumber

SUPPORTED_SUFFIXES = {".pdf", ".txt", ".md"}


class ResumeParseError(Exception):
    """Raised when a resume cannot be read."""


def read_pdf(source) -> str:
    """Extract text from a PDF path or file-like object."""
    try:
        with pdfplumber.open(source) as pdf:
            pages = [page.extract_text() or "" for page in pdf.pages]
    except Exception as exc:  # pdfplumber raises many different errors
        raise ResumeParseError(f"Could not read PDF: {exc}") from exc
    text = "\n".join(pages).strip()
    if not text:
        raise ResumeParseError("PDF contains no extractable text (scanned image? try OCR).")
    return text


def read_resume(path: str | Path) -> str:
    """Return raw text from a PDF or UTF-8 text resume."""
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED_SUFFIXES:
        raise ResumeParseError(f"Unsupported file type '{suffix}' for {path.name}")
    if suffix == ".pdf":
        return read_pdf(path)
    try:
        text = path.read_text(encoding="utf-8", errors="ignore").strip()
    except OSError as exc:
        raise ResumeParseError(f"Could not read {path.name}: {exc}") from exc
    if not text:
        raise ResumeParseError(f"{path.name} contains no text.")
    return text


def read_bytes(filename: str, data: bytes) -> str:
    """Read an uploaded file held in memory (used by the web UI)."""
    suffix = Path(filename).suffix.lower()
    if suffix == ".pdf":
        return read_pdf(io.BytesIO(data))
    if suffix in SUPPORTED_SUFFIXES:
        text = data.decode("utf-8", errors="ignore").strip()
        if not text:
            raise ResumeParseError(f"{filename} contains no text.")
        return text
    raise ResumeParseError(f"Unsupported file type '{suffix}' for {filename}")
