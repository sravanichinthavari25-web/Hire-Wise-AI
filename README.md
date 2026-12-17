# HireWise AI – Intelligent Candidate Screening and Recruitment Automation System

A web application that helps recruiters screen resumes faster. Upload resumes, extract candidate details automatically, compare them with a job description using NLP (TF-IDF + cosine similarity) and get a ranked list of candidates. **Final decisions always stay with the recruiter.**

## Problem Statement
Recruiters receive hundreds of resumes for one job. Reading each one manually is slow, tiring and inconsistent. HireWise AI automates the first screening step so recruiters can focus on the best-fitting candidates.

## Objectives
- Reduce manual resume screening.
- Automatically extract candidate information.
- Identify candidate skills and qualifications.
- Match resumes with job descriptions.
- Rank candidates by matching score.
- Save recruiters' time.

## Technologies Used
| Area | Tools |
|---|---|
| Frontend | HTML5, CSS3, JavaScript, Bootstrap 5 |
| Backend | Python, Flask |
| Database | SQLite |
| AI / ML | NLP, scikit-learn, TF-IDF, Cosine Similarity |
| Resume reading | PyMuPDF (PDF), python-docx (DOCX) |

## Main Features
1. Recruiter registration, login and logout (passwords are hashed)
2. Resume upload (PDF/DOCX) with validation
3. Resume parsing: name, email, phone, education, skills, experience
4. Job description management
5. AI skill matching: matched and missing skills + similarity score
6. Candidate ranking (best match first)
7. Recruiter dashboard (resumes, jobs, screened candidates, top matches)
8. Candidate screening report with summary
9. Recruiter decisions: Shortlist / Keep pending / Reject (never automatic)

## How the score works
`Final score = 60% × required-skill match + 40% × TF-IDF cosine similarity`
Name, email, phone, gender, age/date of birth, religion, marital status, nationality, caste and address are **removed before matching**, so they never affect a ranking.

## Folder Structure
```
hirewise-ai/
├── app.py                    # Flask routes (the "brain" of the website)
├── resume_parser.py          # Extracts details from PDF/DOCX
├── matcher.py                # TF-IDF + cosine similarity scoring
├── create_sample_resumes.py  # Makes fake resumes for testing
├── test_app.py               # Automatic tests
├── requirements.txt
├── templates/                # HTML pages
├── static/css, static/js     # Styling and JavaScript
├── uploads/                  # Uploaded resumes (random file names, not uploaded to GitHub)
├── database/                 # schema.sql + SQLite file (created automatically)
└── sample_resumes/           # 6 fake resumes (3 PDF, 3 DOCX)
```

## Installation
1. Install Python 3.9+ from python.org (tick **Add Python to PATH**) and VS Code.
2. Open the project folder in VS Code and open the terminal (Ctrl + `).
3. Create and activate a virtual environment:
   - Windows: `python -m venv venv` then `venv\Scripts\activate`
   - Mac/Linux: `python3 -m venv venv` then `source venv/bin/activate`
4. Install libraries: `pip install -r requirements.txt`

## How to Run
```
python app.py
```
Open http://127.0.0.1:5000 in your browser. The database is created automatically.

Quick demo: Register → Jobs → add "Python Developer" with skills `python, flask, sql, git, html, rest api` → Upload Resumes → select all files in `sample_resumes/` → view ranking.

Run the tests with `python test_app.py`.

## Screenshots
Add your screenshots to a `screenshots/` folder and link them here:
- Home page: `![Home](screenshots/home.png)`
- Dashboard: `![Dashboard](screenshots/dashboard.png)`
- Ranking: `![Results](screenshots/results.png)`
- Candidate report: `![Report](screenshots/report.png)`

## Responsible AI / Privacy
- Scores are suggestions; nobody is rejected automatically.
- Sensitive personal details are excluded from scoring.
- Each recruiter can only see their own data; resumes are stored under random file names and can be deleted.
- Forms use CSRF tokens; uploads are checked for type and size.

## Limitations
- Scanned (image-only) PDFs cannot be read (no OCR).
- Parsing is rule-based, so unusual resume layouts may be extracted imperfectly.
- Skills are matched by keywords, so "Python (basic)" counts the same as "Python expert".

## Future Enhancements
- OCR for scanned resumes, semantic matching with transformer models
- Email notifications to candidates, export results to Excel/PDF
- Admin role, charts on the dashboard, deployment on a cloud server
