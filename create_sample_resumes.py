"""
create_sample_resumes.py
Creates 6 FAKE resumes (3 DOCX + 3 PDF) inside the sample_resumes/ folder for testing.
Run once:  python create_sample_resumes.py
All names, emails and phone numbers are made up.
"""
import os
import pymupdf
from docx import Document

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_resumes")
os.makedirs(OUT, exist_ok=True)

RESUMES = [
    ("Aarav_Sharma", "docx", """Aarav Sharma
aarav.sharma@example.com | +91 98765 43210
Gender: Male
Date of Birth: 14 March 2002

Profile
Backend developer with 2 years of experience building web applications.

Education
B.Tech in Computer Science, ABC Institute of Technology, 2024

Skills
Python, Flask, SQL, SQLite, Git, HTML, CSS, REST API, Bootstrap

Experience
Python Developer Intern - TechNova Pvt Ltd
- Built REST API services using Flask and SQL databases
- Used Git and GitHub for teamwork in an agile team

Projects
Library Management System using Flask and SQLite"""),
    ("Priya_Reddy", "pdf", """Priya Reddy
priya.reddy@example.com
Phone: +91 91234 56780
Gender: Female
Marital Status: Single

Education
B.Tech in Information Technology, XYZ Engineering College, 2023

Skills
Python, Django, SQL, MySQL, Git, HTML, CSS, JavaScript

Experience
Software Engineer - 1.5 years at CodeCraft Solutions
- Developed Django web applications with MySQL
- Wrote unit testing scripts and fixed bugs"""),
    ("Rohan_Mehta", "docx", """Rohan Mehta
rohan.mehta@example.com | 9988776655

Education
B.E in Computer Engineering, PQR College, 2025

Skills
Java, SQL, HTML, Git, Python (basic), OOP, Data Structures

Projects
Student Marks Portal using Java and MySQL
Simple Python calculator"""),
    ("Sneha_Iyer", "pdf", """Sneha Iyer
sneha.iyer@example.com
+91 90000 11122

Education
M.Sc in Data Science, LMN University, 2024

Skills
Python, Pandas, NumPy, Machine Learning, Scikit-learn, SQL, Matplotlib, Data Analysis

Experience
Data Analyst Intern - 6 months
- Built machine learning models and dashboards
- Cleaned and analysed large datasets using Python and SQL"""),
    ("Karthik_Naidu", "docx", """Karthik Naidu
karthik.naidu@example.com | +91 95555 66677
Gender: Male
Religion: Hindu

Education
Diploma in Computer Applications, DEF Polytechnic, 2022

Skills
HTML, CSS, JavaScript, React, Bootstrap, Photoshop

Experience
Web Designer - 3 years at PixelWorks
- Designed responsive websites using HTML, CSS and Bootstrap"""),
    ("Ananya_Singh", "pdf", """Ananya Singh
ananya.singh@example.com
+91 97777 88899
Date of Birth: 02 July 2003

Education
B.Tech (2nd year) in Computer Science, GHI Institute

Skills
C, C++, Python (beginner), Communication, Teamwork

Projects
Tic Tac Toe game in C++"""),
]

for name, ext, text in RESUMES:
    path = os.path.join(OUT, f"{name}.{ext}")
    if ext == "docx":
        doc = Document()
        for line in text.splitlines():
            doc.add_paragraph(line)
        doc.save(path)
    else:
        pdf = pymupdf.open()
        page = pdf.new_page()
        page.insert_textbox(pymupdf.Rect(50, 50, 545, 790), text, fontsize=11)
        pdf.save(path)
        pdf.close()
    print("created", path)
