"""
test_app.py - automatic test of the whole project.  Run:  python test_app.py
Uses a temporary database, so your real data is not touched.
"""
import os, re, tempfile, glob

tmp = tempfile.mkdtemp()
os.environ["HIREWISE_DB"] = os.path.join(tmp, "test.db")
os.environ["HIREWISE_UPLOADS"] = os.path.join(tmp, "uploads")

import app as hw
from resume_parser import parse_resume
from matcher import screen_resume

client = hw.app.test_client()
passed = 0


def check(cond, msg):
    global passed
    assert cond, "FAILED: " + msg
    passed += 1
    print("PASS:", msg)


def token(url="/login"):
    html = client.get(url).get_data(as_text=True)
    return re.search(r'name="csrf_token" value="([^"]+)"', html).group(1)


# --- security basics
check(client.get("/dashboard").status_code == 302, "dashboard needs login")
check(client.post("/login", data={"email": "a@b.com", "password": "x"}).status_code == 400, "POST without CSRF token is blocked")

# --- register + login
r = client.post("/register", data={"csrf_token": token("/register"), "name": "Test Recruiter", "email": "rec@example.com",
                                   "password": "password123", "confirm": "password123"}, follow_redirects=True)
check("Account created" in r.get_data(as_text=True), "registration works")
r = client.post("/login", data={"csrf_token": token(), "email": "rec@example.com", "password": "wrongpass"})
check("Wrong email or password" in r.get_data(as_text=True), "wrong password rejected")
r = client.post("/login", data={"csrf_token": token(), "email": "rec@example.com", "password": "password123"}, follow_redirects=True)
check("Recruiter Dashboard" in r.get_data(as_text=True), "login works")

# --- job
r = client.post("/jobs", data={"csrf_token": token("/jobs"), "title": "Python Developer",
                               "required_skills": "Python, Flask, SQL, Git, HTML, REST API",
                               "qualifications": "B.Tech in Computer Science",
                               "description": "Build web applications using Python and Flask with SQL databases and REST APIs."},
                follow_redirects=True)
check("Job saved" in r.get_data(as_text=True), "job saved")

# --- upload all sample resumes + 2 bad files
files = sorted(glob.glob("sample_resumes/*"))
data = {"csrf_token": token("/upload"), "job_id": "1"}
data["resumes"] = [(open(f, "rb"), os.path.basename(f)) for f in files]
data["resumes"].append((__import__("io").BytesIO(b"hello"), "notes.txt"))
data["resumes"].append((__import__("io").BytesIO(b"not really a pdf"), "fake.pdf"))
r = client.post("/upload", data=data, content_type="multipart/form-data", follow_redirects=True)
html = r.get_data(as_text=True)
check("6 resume(s) uploaded" in html, "6 valid resumes uploaded")
check("notes.txt" in html and "fake.pdf" in html, "invalid files rejected with messages")

# --- ranking
rows = hw.sqlite3.connect(os.environ["HIREWISE_DB"]).execute(
    "SELECT c.name, s.score FROM screenings s JOIN candidates c ON c.id=s.candidate_id ORDER BY s.score DESC").fetchall()
print("\nRanking:"); [print(f"  {n:15s} {s}%") for n, s in rows]; print()
check(rows[0][0].startswith("Aarav"), "Aarav (best fit) ranked #1")
check(rows[-1][1] < 35, "weakest candidate has a low score")
check(rows[0][1] > rows[1][1] > rows[-1][1], "scores are ordered")

# --- parsing quality
p = parse_resume("sample_resumes/Aarav_Sharma.docx", "docx")
check(p["name"] == "Aarav Sharma" and p["email"] == "aarav.sharma@example.com" and "98765" in p["phone"], "name/email/phone extracted (DOCX)")
p2 = parse_resume("sample_resumes/Priya_Reddy.pdf", "pdf")
check(p2["name"] == "Priya Reddy" and "django" in p2["skills"] and "B.Tech" in p2["education"], "name/skills/education extracted (PDF)")

# --- fairness: gender / DOB lines must not change the score
job = {"title": "Python Developer", "description": "", "required_skills": "python, flask, sql", "qualifications": ""}
base = "Jane Doe\nSkills: Python, Flask, SQL\nExperience 2 years"
a = screen_resume(base, "Jane Doe", job)["score"]
b = screen_resume(base + "\nGender: Female\nDate of Birth: 01 Jan 1999\nReligion: X", "Jane Doe", job)["score"]
check(a == b, "gender / DOB / religion do not affect the score")

# --- pages, decision, privacy
check("Candidate Ranking" in client.get("/results/1").get_data(as_text=True), "results page loads")
check(client.get("/candidate/1/1").status_code == 200, "candidate details page loads")
r = client.post("/screening/1/decision", data={"csrf_token": token("/jobs"), "status": "Shortlisted"}, follow_redirects=True)
check("marked as Shortlisted" in r.get_data(as_text=True), "recruiter decision saved")
r = client.post("/results/1/rescreen", data={"csrf_token": token("/jobs")}, follow_redirects=True)
status = hw.sqlite3.connect(os.environ["HIREWISE_DB"]).execute("SELECT status FROM screenings WHERE id=1").fetchone()[0]
check(status == "Shortlisted", "re-screening keeps the recruiter's decision")
check("Screened Candidates" in client.get("/dashboard").get_data(as_text=True), "dashboard loads")

# another recruiter must not see our data
other = hw.app.test_client()
t = re.search(r'name="csrf_token" value="([^"]+)"', other.get("/register").get_data(as_text=True)).group(1)
other.post("/register", data={"csrf_token": t, "name": "Other", "email": "o@example.com", "password": "password123", "confirm": "password123"})
t = re.search(r'name="csrf_token" value="([^"]+)"', other.get("/login").get_data(as_text=True)).group(1)
other.post("/login", data={"csrf_token": t, "email": "o@example.com", "password": "password123"})
check(other.get("/candidate/1/1").status_code == 404 and other.get("/results/1").status_code == 404, "other recruiters cannot see our candidates")

# delete candidate removes file
n_before = len(os.listdir(os.environ["HIREWISE_UPLOADS"]))
client.post("/candidate/1/delete", data={"csrf_token": token("/jobs")})
check(len(os.listdir(os.environ["HIREWISE_UPLOADS"])) == n_before - 1, "deleting a candidate also deletes the file")
check(client.get("/logout", follow_redirects=True).status_code == 200, "logout works")
print(f"\nAll {passed} checks passed.")
