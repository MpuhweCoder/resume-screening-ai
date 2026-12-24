from resume_screener.sections import (
    estimate_years_experience,
    extract_email,
    extract_name,
    split_sections,
)

RESUME = """Jane Doe
jane@example.com | 555-0100

SKILLS
Python, SQL

EXPERIENCE
Engineer, Acme (2020 - 2022)
Senior Engineer, Beta (2022 - 2024)

EDUCATION
B.Sc. Computer Science (2019)
"""


def test_sections_split():
    sections = split_sections(RESUME)
    assert sections["skills"] == ["Python, SQL"]
    assert len(sections["experience"]) == 2
    assert sections["education"] == ["B.Sc. Computer Science (2019)"]


def test_name_and_email():
    assert extract_name(RESUME) == "Jane Doe"
    assert extract_email(RESUME) == "jane@example.com"


def test_years_from_ranges():
    assert estimate_years_experience(RESUME, split_sections(RESUME)["experience"]) == 4.0


def test_overlapping_ranges_not_double_counted():
    text = "A (2020 - 2023)\nB (2021 - 2022)"
    assert estimate_years_experience(text, text.splitlines()) == 3.0


def test_stated_years_fallback():
    assert estimate_years_experience("7 years of experience in sales") == 7.0
    assert estimate_years_experience("35 years old") is None
    assert estimate_years_experience("Age: 35 years of experience") is None
