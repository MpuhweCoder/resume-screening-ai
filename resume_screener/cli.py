"""Command-line interface:  python -m resume_screener.cli --jd JD.txt --resumes DIR"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .parser import SUPPORTED_SUFFIXES
from .pipeline import screen_resumes
from .report import candidate_summary, to_markdown, write_csv


def collect_files(paths: list[str]) -> list[Path]:
    files: list[Path] = []
    for p in map(Path, paths):
        if p.is_dir():
            files += sorted(f for f in p.iterdir() if f.suffix.lower() in SUPPORTED_SUFFIXES)
        elif p.exists():
            files.append(p)
        else:
            print(f"warning: {p} not found", file=sys.stderr)
    return files


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Rank resumes against a job description.")
    parser.add_argument("--jd", required=True, help="Path to the job description (.txt)")
    parser.add_argument("--resumes", required=True, nargs="+", help="Resume files and/or directories (.pdf/.txt)")
    parser.add_argument("--csv", help="Write the ranking to this CSV file")
    parser.add_argument("--markdown", help="Write a Markdown report to this file")
    parser.add_argument("--top", type=int, default=0, help="Only show the top N candidates")
    args = parser.parse_args(argv)

    jd_path = Path(args.jd)
    if not jd_path.exists():
        print(f"error: job description not found: {jd_path}", file=sys.stderr)
        return 2
    files = collect_files(args.resumes)
    if not files:
        print("error: no resume files found", file=sys.stderr)
        return 2

    candidates, errors = screen_resumes(jd_path.read_text(encoding="utf-8"), files)
    shown = candidates[: args.top] if args.top else candidates
    for cand in shown:
        print(candidate_summary(cand), end="\n\n")
    for name, message in errors.items():
        print(f"skipped {name}: {message}", file=sys.stderr)

    if args.csv:
        print(f"CSV written to {write_csv(candidates, args.csv)}")
    if args.markdown:
        Path(args.markdown).write_text(to_markdown(candidates, jd_path.stem.replace('_', ' ').title()), encoding="utf-8")
        print(f"Markdown report written to {args.markdown}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
