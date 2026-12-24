from resume_screener.skills import extract_skills


def test_basic_extraction():
    skills = extract_skills("Experienced in Python, SQL and Docker.")
    assert {"python", "sql", "docker"} <= set(skills)


def test_special_characters():
    skills = extract_skills("Skills: C++, C#, Node.js, CI/CD")
    assert {"c++", "c#", "node.js", "ci/cd"} <= set(skills)


def test_aliases_are_canonicalised():
    assert "natural language processing" in extract_skills("I do NLP research")
    assert "scikit-learn" in extract_skills("models built with sklearn")


def test_implied_skills():
    skills = extract_skills("Built models in PyTorch")
    assert "deep learning" in skills and "machine learning" in skills


def test_no_false_positive_for_single_letter_words():
    assert "r" not in extract_skills("I like to go there and read a lot")


def test_r_detected_in_skill_list():
    assert "r" in extract_skills("SKILLS\nPython, R, SQL")
