from flask import Flask, render_template, request
import os
from PyPDF2 import PdfReader

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/analyze", methods=["POST"])
def analyze():

    file = request.files["resume"]

    filepath = os.path.join(
        app.config["UPLOAD_FOLDER"],
        file.filename
    )

    file.save(filepath)

    resume_text = ""

    try:
        reader = PdfReader(filepath)

        for page in reader.pages:
            text = page.extract_text()

            if text:
                resume_text += text

    except:
        resume_text = ""

    resume_text = resume_text.lower()

    required_skills = [
        "python",
        "sql",
        "machine learning",
        "flask",
        "git",
        "html",
        "css"
    ]

    matched_skills = []
    missing_skills = []

    for skill in required_skills:

        if skill in resume_text:
            matched_skills.append(skill.title())
        else:
            missing_skills.append(skill.title())

    match_percentage = int(
        (len(matched_skills) / len(required_skills)) * 100
    )

    score = match_percentage

    if score >= 80:
        rating = "Excellent ⭐"
    elif score >= 60:
        rating = "Good 👍"
    elif score >= 40:
        rating = "Average 🙂"
    else:
        rating = "Needs Improvement ⚠️"

    recommendations = []

    if missing_skills:
        recommendations.append(
            "Add missing technical skills"
        )

    recommendations.append(
        "Include more projects and achievements"
    )

    return render_template(
        "result.html",
        score=score,
        rating=rating,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        recommendations=recommendations,
        match_percentage=match_percentage
    )

if __name__ == "__main__":
    app.run(debug=True)