"""Flask web application for the Resume Skill Advisor."""

from __future__ import annotations

import logging
import sys
from pathlib import Path

from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from frontend.skill_advisor import analyze_resume_text, extract_text_from_upload


logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger(__name__)


def create_app() -> Flask:
    """Create and configure the Flask application."""
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static",
    )
    app.config["SECRET_KEY"] = "resume-skill-advisor"
    app.config["MAX_CONTENT_LENGTH"] = 256 * 1024 * 1024
    app.config["TEMPLATES_AUTO_RELOAD"] = True

    @app.get("/")
    def index():
        return render_template("index.html", active_page="home", analysis=None)

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            return redirect(url_for("index"))
        return render_template("login.html", active_page="login")

    @app.route("/candidate", methods=["GET", "POST"])
    def candidate_login():
        return redirect(url_for("login"))

    @app.post("/analyze-resume")
    def analyze_resume():
        resume_file = request.files.get("resume_file")

        if not resume_file or not resume_file.filename:
            flash("Please upload a resume file first.", "warning")
            return redirect(url_for("index"))

        try:
            resume_text = extract_text_from_upload(resume_file)
            if not resume_text.strip():
                flash("Could not read text from the uploaded resume.", "danger")
                return redirect(url_for("index"))

            analysis = analyze_resume_text(resume_text)
            return render_template(
                "index.html",
                active_page="home",
                analysis=analysis,
                uploaded_filename=resume_file.filename,
            )
        except Exception as exc:
            logger.exception("Resume skill analysis failed")
            flash(f"Resume skill analysis failed: {exc}", "danger")
            return redirect(url_for("index"))

    @app.get("/dashboard")
    def dashboard():
        return redirect(url_for("index"))

    @app.post("/analyze")
    def analyze():
        return redirect(url_for("index"))

    @app.post("/upload")
    def upload():
        return redirect(url_for("index"))

    @app.route("/candidates", methods=["GET", "POST"])
    def candidates():
        return redirect(url_for("login"))

    @app.get("/related-jobs")
    def related_jobs():
        return redirect(url_for("index"))

    @app.get("/analytics")
    def analytics():
        return redirect(url_for("index"))

    @app.get("/skill-gap")
    def skill_gap():
        return redirect(url_for("index"))

    @app.get("/reports")
    def reports():
        return redirect(url_for("index"))

    @app.get("/settings")
    def settings():
        return redirect(url_for("index"))

    @app.get("/api/chart-data")
    def chart_data():
        return redirect(url_for("index"))

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=False, host="127.0.0.1", port=5050, use_reloader=False)
