"""
matcher.py
Compares a resume with a job description and gives a score from 0 to 100.

Final score = 60% required-skill match  +  40% TF-IDF cosine similarity of the texts.

FAIRNESS: before comparing, we remove the candidate's name, email, phone and lines about
gender, age, date of birth, religion, marital status, nationality, caste and address.
So these can NEVER change a candidate's score.
"""
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

SENSITIVE_LINE = re.compile(
    r"^\s*(gender|sex|dob|date of birth|age|marital status|nationality|religion|caste|"
    r"father'?s? name|mother'?s? name|address|photo)\b", re.IGNORECASE)


def split_skills(text):
    """'Python, Flask ,SQL' -> ['python', 'flask', 'sql']"""
    items = [s.strip().lower() for s in re.split(r"[,\n;]", text or "")]
    return [s for s in dict.fromkeys(items) if s]          # remove blanks and duplicates


def clean_for_matching(text, name=""):
    """Remove personal/sensitive details from the resume text."""
    kept = [ln for ln in text.splitlines() if not SENSITIVE_LINE.match(ln)]
    text = "\n".join(kept)
    text = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", " ", text)   # emails
    text = re.sub(r"\+?\d[\d\s\-()]{8,}\d", " ", text)                             # phones
    if name:
        text = re.sub(re.escape(name), " ", text, flags=re.IGNORECASE)
    return text


def skill_in_text(skill, text):
    pattern = r"(?<![a-z0-9+#])" + re.escape(skill) + r"(?![a-z0-9+#])"
    return re.search(pattern, text.lower()) is not None


def label_for(score):
    if score >= 75:
        return "Strong match"
    if score >= 50:
        return "Moderate match"
    return "Low match"


def screen_resume(resume_text, name, job):
    """job is a dict-like object with title, description, required_skills, qualifications."""
    clean = clean_for_matching(resume_text, name)
    required = split_skills(job["required_skills"])

    # 1) Which required skills are present / missing?
    matched = [s for s in required if skill_in_text(s, clean)]
    missing = [s for s in required if s not in matched]
    skill_score = 100.0 * len(matched) / len(required) if required else 0.0

    # 2) TF-IDF + cosine similarity between resume and job text
    job_text = " ".join([job["title"] or "", job["description"] or "",
                         job["qualifications"] or "", " ".join(required)])
    try:
        tfidf = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        matrix = tfidf.fit_transform([clean, job_text])
        tfidf_score = float(cosine_similarity(matrix[0], matrix[1])[0][0]) * 100
    except ValueError:                       # happens if a text has no usable words
        tfidf_score = 0.0

    final = 0.6 * skill_score + 0.4 * tfidf_score if required else tfidf_score
    final = round(min(final, 100.0), 1)

    summary = (f"{label_for(final)}: matches {len(matched)} of {len(required)} required skills "
               f"({skill_score:.0f}%). Text similarity with the job description is {tfidf_score:.0f}%. ")
    if missing:
        summary += "Missing skills: " + ", ".join(missing) + ". "
    summary += "This score is only a guide - the final decision is yours."

    return {"score": final, "tfidf_score": round(tfidf_score, 1), "skill_score": round(skill_score, 1),
            "matched": matched, "missing": missing, "summary": summary}
