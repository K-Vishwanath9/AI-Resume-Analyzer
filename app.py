
from flask import Flask, render_template, request
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge
from PyPDF2 import PdfReader
import os
import uuid

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"pdf"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


@app.errorhandler(RequestEntityTooLarge)
def handle_large_file(error):
    return "File too large. Maximum upload size is 5 MB.", 413


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():

    file = request.files.get("resume")

    if not file or file.filename == "":
        return "Please select a resume PDF.", 400

    if not allowed_file(file.filename):
        return "Only PDF files are allowed.", 400

    filename = secure_filename(file.filename)

    if not filename:
        return "Invalid filename.", 400

    unique_filename = f"{uuid.uuid4().hex}_{filename}"

    filepath = os.path.join(
        app.config["UPLOAD_FOLDER"],
        unique_filename
    )

    try:
        file.save(filepath)

        reader = PdfReader(filepath)

        if reader.is_encrypted:
            return "Encrypted PDFs are not supported.", 400

        resume_text = ""

        for page in reader.pages:
            text = page.extract_text()

            if text:
                resume_text += text + " "

        if not resume_text.strip():
            return "No readable text found in this PDF.", 400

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

    except Exception:
        app.logger.exception("Resume processing failed")
        return "Unable to process this PDF. Please upload a valid PDF.", 400

    finally:
        if os.path.exists(filepath):
            os.remove(filepath)


if __name__ == "__main__":
    app.run(debug=False)
