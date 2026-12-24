"""Extract structured fields from the plain text of a CV (French or English).

This module has no user interface, so it can be tested and reused on its own.
"""

import re
import unicodedata

SECTION_HEADINGS = {
    "profile": ["profil", "a propos", "about", "about me", "summary", "resume", "presentation"],
    "experience": [
        "experience",
        "experiences",
        "experience professionnelle",
        "experiences professionnelles",
        "parcours professionnel",
        "work experience",
        "professional experience",
    ],
    "education": [
        "formation",
        "formations",
        "education",
        "etudes",
        "parcours academique",
        "formation academique",
        "diplomes",
    ],
    "skills": [
        "competences",
        "competences techniques",
        "competences professionnelles",
        "skills",
        "technical skills",
        "hard skills",
        "expertise",
    ],
    "soft_skills": ["soft skills", "savoir-etre", "qualites", "competences personnelles"],
    "languages": ["langues", "languages", "competences linguistiques"],
    "certifications": ["certifications", "certificats", "certificates", "accreditations"],
    "interests": ["centres d'interet", "centre d'interet", "loisirs", "interests", "hobbies"],
    "other": ["projets", "projects", "references", "contact", "publications", "divers"],
}
_HEADING_TO_SECTION = {name: section for section, names in SECTION_HEADINGS.items() for name in names}

_BULLETS = " \t-–—•*▪●◦·"
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
_PHONES = {
    "fr": re.compile(r"(?:\+33\s*(?:\(0\)\s*)?|\b0)[1-9](?:[\s.\-/]*\d{2}){4}\b"),
    "en": re.compile(r"(?:\+?\d{1,3}[-.\s]?)?(?:\d{3}[-.\s]?){2}\d{4}\b"),
}
_ANY_PHONE = re.compile(r"[+\d][\d\s().-]{6,}\d\b")
_YEARS = re.compile(r"(\d+)\s*\+?\s*(?:années|ans|an|years|year)\s+(?:d'|d’|of\s+)?(?:expériences?|experience)", re.I)
_DIPLOMA = re.compile(
    r"\b\d{4}\b|diplôme|master|licence|\bbac\b|certificat|brevet|ingénieur|bachelor|degree|doctorat|phd", re.I
)
_LEADERSHIP = ("diriger", "manager", "superviser", "lead", "manage", "direct", "oversee")
_INTERMEDIATE = ("développer", "concevoir", "analyser", "implémenter", "develop", "design", "analyze", "implement")


def normalize(text: str) -> str:
    """Lowercase, without accents, with straight apostrophes and single spaces."""
    text = unicodedata.normalize("NFKD", text.replace("’", "'"))
    text = "".join(char for char in text if not unicodedata.combining(char))
    return re.sub(r"\s+", " ", text).strip().lower()


def split_sections(text: str) -> dict[str, list[str]]:
    """Group the lines of a CV under the heading that precedes them.

    Handles headings on their own line and the `Heading: content` form.
    """
    sections: dict[str, list[str]] = {}
    current = None
    for line in text.splitlines():
        if not line.strip():
            continue
        heading, separator, rest = line.partition(":")
        section = _HEADING_TO_SECTION.get(normalize(heading.strip(_BULLETS)))
        if section:
            current = section
            sections.setdefault(section, [])
            if separator and rest.strip():
                sections[section].append(rest.strip())
        elif current:
            sections[current].append(line.strip())
    return sections


def _items(lines: list[str], separators: str = r"[,;•]") -> list[str]:
    """Split lines into clean, unique items."""
    parts = (part.strip(_BULLETS) for line in lines for part in re.split(separators, line))
    return list(dict.fromkeys(part for part in parts if part))


def extract_name(text: str, entities: list[tuple[str, str]]) -> tuple[str, str]:
    """First and last name, from the first person entity or the first line."""
    candidates = [value.strip().split("\n")[0] for value, label in entities if label in ("PERSON", "PER")]
    first_line = next((line.strip() for line in text.splitlines() if line.strip()), "")
    if re.fullmatch(r"[^\d@:,]+", first_line) and normalize(first_line) not in _HEADING_TO_SECTION:
        words = first_line.split()
        if 2 <= len(words) <= 4 and all(word[0].isupper() for word in words):
            candidates.insert(0, first_line)
    for candidate in candidates:
        words = candidate.split()
        if len(words) >= 2:
            return words[0], " ".join(words[1:])
    return "", ""


def extract_email(text: str) -> str:
    """First e-mail address, or an empty string."""
    match = _EMAIL.search(text)
    return match.group() if match else ""


def extract_phone(text: str, lang_code: str) -> str:
    """First phone number, or an empty string."""
    match = _PHONES["fr" if lang_code == "fr" else "en"].search(text) or _ANY_PHONE.search(text)
    return match.group().strip() if match else ""


def extract_profile(text: str) -> str:
    """Profile section, or the first long paragraph."""
    section = split_sections(text).get("profile")
    if section:
        return " ".join(section)
    paragraphs = text.split("\n\n")
    return next((p.strip() for p in paragraphs[:3] if len(paragraphs) > 1 and len(p.split()) > 15), "")


def extract_skills(text: str, entities: list[tuple[str, str]]) -> list[str]:
    """Skills section, completed with the skills found by the NER models."""
    skills = _items(split_sections(text).get("skills", []))
    skills += [value.strip(_BULLETS) for value, label in entities if label in ("SKILL", "COMPETENCE", "TECHNOLOGY")]
    unique: dict[str, str] = {}
    for skill in skills:
        if skill:
            unique.setdefault(normalize(skill), skill)
    return list(unique.values())


def extract_education(text: str) -> list[str]:
    """One entry per degree. Extra lines are attached to the degree above them."""
    entries: list[str] = []
    for line in split_sections(text).get("education", []):
        is_new = line[0] in _BULLETS or _DIPLOMA.search(line) or not entries
        value = line.strip(_BULLETS)
        if is_new:
            entries.append(value)
        else:
            entries[-1] += f" | {value}"
    return [entry for entry in entries if entry]


def extract_certifications(text: str) -> list[str]:
    """Certifications section, one item per line."""
    return _items(split_sections(text).get("certifications", []), separators=r"[;•]")


def extract_languages(text: str) -> list[str]:
    """Languages section."""
    return _items(split_sections(text).get("languages", []))


def extract_experience_level(text: str, verbs: list[str]) -> str:
    """Junior, Intermédiaire or Senior, from stated years or from the verbs used."""
    match = _YEARS.search(text)
    if match:
        years = int(match.group(1))
        return "Junior" if years < 3 else "Intermédiaire" if years < 8 else "Senior"
    joined = " ".join(verbs).lower()
    if any(verb in joined for verb in _LEADERSHIP):
        return "Senior"
    if any(verb in joined for verb in _INTERMEDIATE):
        return "Intermédiaire"
    return "Junior"


def compute_matching_score(text: str, keywords: list[str]) -> float:
    """Percentage of the job keywords that appear in the CV (accents and case ignored)."""
    wanted = {normalize(keyword) for keyword in keywords if keyword.strip()}
    if not wanted:
        return 0.0
    haystack = normalize(text)
    found = sum(bool(re.search(rf"(?<!\w){re.escape(keyword)}(?!\w)", haystack)) for keyword in wanted)
    return round(100 * found / len(wanted), 2)
