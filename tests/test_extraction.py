import json
from pathlib import Path

import pytest

import cv_extraction as cv

CV_FR = """Björn Nguyen

Email: bjorn.nguyen@example.com
Téléphone: 06 84 37 91 93

Profil

Analyste avec 5 années d'expérience.

Formation

- Master Finance, HEC Paris
- Prépa ECE, Lycée Louis-le-Grand

Compétences techniques

- Python
- Power BI

Soft skills

- Empathie

Langues

- Français (natif)
- Anglais (C1)

Centres d'intérêt

- Musique
"""


def test_french_cv():
    assert cv.extract_name(CV_FR, []) == ("Björn", "Nguyen")
    assert cv.extract_email(CV_FR) == "bjorn.nguyen@example.com"
    assert cv.extract_phone(CV_FR, "fr") == "06 84 37 91 93"
    assert cv.extract_profile(CV_FR) == "Analyste avec 5 années d'expérience."
    assert cv.extract_education(CV_FR) == ["Master Finance, HEC Paris", "Prépa ECE, Lycée Louis-le-Grand"]
    assert cv.extract_languages(CV_FR) == ["Français (natif)", "Anglais (C1)"]
    assert cv.extract_certifications(CV_FR) == []


def test_skills_are_not_repeated():
    assert cv.extract_skills(CV_FR, [("- python", "COMPETENCE"), ("SQL", "COMPETENCE")]) == [
        "Python",
        "Power BI",
        "SQL",
    ]


def test_english_cv_with_inline_sections():
    text = "Jane Doe\nPhone: 415-555-0132\nSkills: Python, SQL; Docker\nLanguages: English, French"
    assert cv.extract_skills(text, []) == ["Python", "SQL", "Docker"]
    assert cv.extract_languages(text) == ["English", "French"]
    assert cv.extract_phone(text, "en") == "415-555-0132"


def test_name_comes_from_the_entity_when_the_first_line_is_a_title():
    text = "CURRICULUM VITAE 2026\nAnna Rossi\n"
    assert cv.extract_name(text, [("Anna Rossi\nEmail", "PER")]) == ("Anna", "Rossi")


def test_degree_details_stay_with_their_degree():
    text = "Education\nMaster in AI, 2024\nWith honours\nBachelor in Maths, 2022"
    assert cv.extract_education(text) == ["Master in AI, 2024 | With honours", "Bachelor in Maths, 2022"]


@pytest.mark.parametrize(
    ("sentence", "verbs", "level"),
    [
        ("2 ans d'expérience", [], "Junior"),
        ("5 années d'expérience", [], "Intermédiaire"),
        ("10 years of experience", [], "Senior"),
        ("", ["superviser"], "Senior"),
        ("", ["développer"], "Intermédiaire"),
        ("", [], "Junior"),
    ],
)
def test_experience_level(sentence, verbs, level):
    assert cv.extract_experience_level(sentence, verbs) == level


@pytest.mark.parametrize(
    ("keywords", "score"),
    [
        (["python", "Power BI"], 100),
        (["python", "java"], 50),
        (["experience"], 100),  # accents are ignored
        (["bi", "pyth"], 50),  # whole words only
        ([], 0),
    ],
)
def test_matching_score(keywords, score):
    assert cv.compute_matching_score(CV_FR, keywords) == score


def test_unreadable_cv_scores_zero():
    assert cv.compute_matching_score("", ["python"]) == 0


def test_every_synthetic_cv_is_read_correctly():
    path = Path(__file__).resolve().parents[1] / "dataset_labeled_cvs.json"
    for task in json.loads(path.read_text(encoding="utf-8")):
        text = task["data"]["text"]
        assert " ".join(cv.extract_name(text, [])) == text.strip().splitlines()[0].strip()
        assert f"Email: {cv.extract_email(text)}" in text
        assert not any("intérêt" in language for language in cv.extract_languages(text))
