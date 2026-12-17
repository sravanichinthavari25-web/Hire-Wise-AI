"""
resume_parser.py
Reads a PDF/DOCX resume and extracts: name, email, phone, education, skills, experience.
Uses simple rules (regular expressions + keyword lists) so it is easy to understand.
"""
import re
import pymupdf                    # PyMuPDF - reads PDF files
from docx import Document        # python-docx - reads DOCX files

# A list of skills the parser can recognise. Add more skills here any time!
SKILL_LIST = [
    "python", "java", "c", "c++", "c#", "javascript", "typescript", "html", "css", "sql",
    "mysql", "postgresql", "sqlite", "mongodb", "flask", "django", "fastapi", "react",
    "angular", "node.js", "express", "bootstrap", "git", "github", "docker", "linux",
    "rest api", "machine learning", "deep learning", "nlp", "data analysis", "pandas",
    "numpy", "scikit-learn", "tensorflow", "pytorch", "matplotlib", "excel", "power bi",
    "tableau", "aws", "azure", "data structures", "algorithms", "oop", "agile", "testing",
    "communication", "teamwork", "problem solving", "leadership", "php", "android", "kotlin",
]

DEGREE_WORDS = ["b.tech", "btech", "b.e", "m.tech", "mtech", "b.sc", "bsc", "m.sc", "msc",
                "bca", "mca", "mba", "bachelor", "master", "phd", "diploma", "b.com", "intermediate",
                "high school", "secondary"]

# Words that look like headings (so we do not mistake them for a person's name)
HEADING_WORDS = ["resume", "curriculum", "vitae", "profile", "summary", "objective", "education",
                 "skills", "experience", "projects", "contact"]


def extract_text(path, ext):
    """Return all text inside the resume file."""
    if ext == "pdf":
        with pymupdf.open(path) as pdf:
            return "\n".join(page.get_text() for page in pdf)
    # DOCX: read normal paragraphs and also text inside tables
    doc = Document(path)
    lines = [p.text for p in doc.paragraphs]
    for table in doc.tables:
        for row in table.rows:
            lines.append(" ".join(cell.text for cell in row.cells))
    return "\n".join(lines)


def find_email(text):
    m = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    return m.group(0).lower() if m else ""


def find_phone(text):
    for m in re.finditer(r"\+?\d[\d\s\-()]{8,}\d", text):
        digits = re.sub(r"\D", "", m.group(0))
        if 10 <= len(digits) <= 13:          # a real phone number has 10-13 digits
            return m.group(0).strip()
    return ""


def find_name(text, fallback):
    for line in text.splitlines()[:8]:
        line = line.strip()
        words = line.split()
        if not (2 <= len(words) <= 4):
            continue
        if "@" in line or any(ch.isdigit() for ch in line):
            continue
        if any(h in line.lower() for h in HEADING_WORDS):
            continue
        if all(w.replace(".", "").replace("-", "").isalpha() for w in words):
            return line.title() if line.isupper() else line
    return fallback


def find_skills(text):
    found = []
    lower = text.lower()
    for skill in SKILL_LIST:
        # (?<![a-z0-9+#]) means: the skill must not be glued to other letters (so "c" does not match "cat")
        pattern = r"(?<![a-z0-9+#])" + re.escape(skill) + r"(?![a-z0-9+#])"
        if re.search(pattern, lower):
            found.append(skill)
    return found


def find_education(text):
    lines = []
    for line in text.splitlines():
        low = line.lower()
        if any(re.search(r"(?<![a-z])" + re.escape(w), low) for w in DEGREE_WORDS):
            clean = line.strip(" -•\t")
            if clean and clean not in lines:
                lines.append(clean)
    return "\n".join(lines[:4])


def find_experience(text):
    """Look for '3 years' style phrases and for lines under an Experience heading."""
    years = re.findall(r"(\d+(?:\.\d+)?)\+?\s*(?:years|yrs|year)", text.lower())
    parts = []
    if years:
        parts.append(f"{max(float(y) for y in years):g} year(s) of experience mentioned")
    section, capture = [], False
    for line in text.splitlines():
        low = line.strip().lower()
        if low in ("experience", "work experience", "professional experience", "internship", "internships"):
            capture = True
            continue
        if capture and low in ("education", "skills", "projects", "certifications", "achievements", "technical skills"):
            break
        if capture and line.strip():
            section.append(line.strip(" -•\t"))
    if section:
        parts.append("\n".join(section[:6]))
    return "\n".join(parts) if parts else "Fresher / no experience section found"


def parse_resume(path, ext, original_name="Unknown"):
    """Main function: returns a dictionary with everything we extracted."""
    text = extract_text(path, ext)
    if len(text.strip()) < 30:
        raise ValueError("Could not read any text (scanned image PDFs are not supported).")
    fallback_name = re.sub(r"[_\-]+", " ", original_name.rsplit(".", 1)[0]).title()
    return {
        "name": find_name(text, fallback_name),
        "email": find_email(text),
        "phone": find_phone(text),
        "education": find_education(text),
        "skills": ", ".join(find_skills(text)),
        "experience": find_experience(text),
        "resume_text": text,
    }
