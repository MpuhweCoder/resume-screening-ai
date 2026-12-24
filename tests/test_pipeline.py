from pathlib import Path

import pytest

from resume_screener.cli import main
from resume_screener.parser import ResumeParseError, read_resume
from resume_screener.pipeline import screen_resumes, screen_texts, screen_uploads, split_job_description
from resume_screener.report import candidate_summary, write_csv
from resume_screener.scoring import tfidf_similarity

ROOT = Path(__file__).resolve().parent.parent
JD = (ROOT / "data" / "job_descriptions" / "data_scientist.txt").read_text()
RESUMES = sorted((ROOT / "data" / "sample_resumes").glob("*.txt"))
PDFS = sorted((ROOT / "data" / "sample_resumes_pdf").glob("*.pdf"))


def test_best_candidate_ranked_first():
    candidates, errors = screen_resumes(JD, RESUMES)
    assert not errors
    assert candidates[0].name == "Priya Sharma"
    assert candidates[-1].name == "Marcus Lee"


def test_scores_sorted_and_bounded():
    candidates, _ = screen_resumes(JD, RESUMES)
    scores = [c.score for c in candidates]
    assert scores == sorted(scores, reverse=True)
    assert all(0 <= s <= 1 for s in scores)
    assert [c.rank for c in candidates] == list(range(1, len(candidates) + 1))


def test_preferred_skills_split():
    required, preferred = split_job_description(JD)
    assert "Python" in required and "MLflow" in preferred


def test_pdf_resumes_supported():
    candidates, errors = screen_resumes(JD, PDFS)
    assert len(candidates) == 2 and not errors
    assert all(c.skills for c in candidates)


def test_mixed_pdf_and_text_uploads_complete_the_assignment_workflow(tmp_path):
    uploads = [(path.name, path.read_bytes()) for path in PDFS]
    uploads.extend((path.name, path.read_bytes()) for path in RESUMES)

    candidates, errors = screen_uploads(JD, uploads)

    assert not errors
    assert len(candidates) == len(PDFS) + len(RESUMES)
    assert [candidate.rank for candidate in candidates] == list(range(1, len(candidates) + 1))
    assert [candidate.score for candidate in candidates] == sorted(
        (candidate.score for candidate in candidates),
        reverse=True,
    )
    assert all(candidate.raw_text for candidate in candidates)
    assert all(candidate.skills and candidate.education and candidate.experience for candidate in candidates)
    assert all("match" in candidate_summary(candidate) for candidate in candidates)

    csv_path = write_csv(candidates, tmp_path / "mixed-ranking.csv")
    assert len(csv_path.read_text(encoding="utf-8").splitlines()) == len(candidates) + 1


def test_unsupported_and_bad_files_reported(tmp_path):
    bad = tmp_path / "resume.docx"
    bad.write_text("x")
    fake_pdf = tmp_path / "broken.pdf"
    fake_pdf.write_text("not really a pdf")
    candidates, errors = screen_resumes(JD, [bad, fake_pdf])
    assert candidates == []
    assert set(errors) == {"resume.docx", "broken.pdf"}
    with pytest.raises(ResumeParseError):
        read_resume(bad)


def test_empty_input():
    assert screen_texts(JD, {}) == []


def test_duplicate_upload_names_are_kept_separate():
    resumes = [
        ("resume.txt", b"Python data analyst with SQL experience."),
        ("resume.txt", b"Java backend developer with Spring experience."),
    ]

    candidates, errors = screen_uploads(JD, resumes)

    assert not errors
    assert len(candidates) == 2
    assert {candidate.filename for candidate in candidates} == {
        "resume.txt",
        "resume (2).txt",
    }


def test_empty_text_upload_reports_error():
    candidates, errors = screen_uploads(JD, [("empty.txt", b" \n ")])

    assert candidates == []
    assert errors == {"empty.txt": "empty.txt contains no text."}


def test_similarity_is_zero_for_only_stopword_documents():
    assert tfidf_similarity("the and of", ["and the", "of the"]) == [0.0, 0.0]


def test_csv_export(tmp_path):
    candidates, _ = screen_resumes(JD, RESUMES)
    path = write_csv(candidates, tmp_path / "out.csv")
    lines = path.read_text().splitlines()
    assert len(lines) == len(candidates) + 1
    assert lines[0].startswith("rank,name")
    assert len(lines[0].split(",")) == len(set(lines[0].split(",")))


def test_cli(tmp_path, capsys):
    csv_path = tmp_path / "r.csv"
    code = main(["--jd", str(ROOT / "data/job_descriptions/data_scientist.txt"),
                 "--resumes", str(ROOT / "data/sample_resumes"), "--csv", str(csv_path), "--top", "2"])
    assert code == 0 and csv_path.exists()
    assert "Priya Sharma" in capsys.readouterr().out
