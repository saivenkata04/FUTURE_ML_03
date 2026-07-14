"""Utility helpers for the Flask resume screening dashboard."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import pandas as pd
from werkzeug.datastructures import FileStorage


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
OUTPUT_DIR = PROJECT_ROOT / "outputs"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

RESUME_FILE = RAW_DIR / "Resume.csv"
JOB_FILE = RAW_DIR / "monster_com-job_sample.csv"


def read_csv_if_exists(path: Path) -> pd.DataFrame:
    """Read a CSV file if it exists, otherwise return an empty DataFrame."""
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)


def save_uploaded_file(uploaded_file: FileStorage, destination: Path) -> None:
    """Persist a Flask upload to the expected backend input path."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    uploaded_file.save(destination)


def split_skills(series: pd.Series) -> list[str]:
    """Flatten comma-separated skill values from a series."""
    skills: list[str] = []
    for value in series.fillna("").astype(str):
        skills.extend(skill.strip() for skill in value.split(",") if skill.strip())
    return skills


def score_color(value: float) -> str:
    """Return a visual status color for a score."""
    if value >= 90:
        return "#22c55e"
    if value >= 75:
        return "#3b82f6"
    if value >= 60:
        return "#f59e0b"
    return "#ef4444"


def build_reports_zip() -> bytes:
    """Create an in-memory ZIP containing generated reports and charts."""
    buffer = BytesIO()
    report_files = [
        OUTPUT_DIR / "ranking.csv",
        OUTPUT_DIR / "candidate_scores.csv",
        OUTPUT_DIR / "skill_gap_report.csv",
        OUTPUT_DIR / "similarity_chart.png",
        OUTPUT_DIR / "score_distribution.png",
        OUTPUT_DIR / "top_candidates.png",
        OUTPUT_DIR / "top_skills.png",
        OUTPUT_DIR / "wordcloud.png",
        OUTPUT_DIR / "similarity_vs_skillmatch.png",
        OUTPUT_DIR / "skill_distribution.png",
    ]

    with ZipFile(buffer, "w", ZIP_DEFLATED) as archive:
        for file_path in report_files:
            if file_path.exists():
                archive.write(file_path, arcname=file_path.name)

    return buffer.getvalue()


def dataframe_records(frame: pd.DataFrame, limit: int | None = None) -> list[dict]:
    """Convert a DataFrame to JSON-friendly records."""
    if frame.empty:
        return []
    if limit is not None:
        frame = frame.head(limit)
    return frame.fillna("").to_dict(orient="records")


def output_summary() -> dict:
    """Return dashboard summary data from generated reports."""
    ranking = read_csv_if_exists(OUTPUT_DIR / "ranking.csv")
    skills = read_csv_if_exists(PROCESSED_DIR / "extracted_skills.csv")
    gaps = read_csv_if_exists(OUTPUT_DIR / "skill_gap_report.csv")

    if ranking.empty:
        return {
            "total_candidates": 0,
            "average_score": 0,
            "highest_score": 0,
            "available_roles": 0,
            "average_similarity": 0,
            "average_skill_match": 0,
            "lowest_score": 0,
            "median_score": 0,
            "top_required_skills": [],
            "top_missing_skills": [],
        }

    return {
        "total_candidates": len(ranking),
        "average_score": round(float(ranking["final_score"].mean()), 2),
        "highest_score": round(float(ranking["final_score"].max()), 2),
        "available_roles": int(ranking["job_title"].nunique()),
        "average_similarity": round(float(ranking["similarity"].mean()), 2),
        "average_skill_match": round(float(ranking["skill_match"].mean()), 2),
        "lowest_score": round(float(ranking["final_score"].min()), 2),
        "median_score": round(float(ranking["final_score"].median()), 2),
        "top_required_skills": top_skills(skills, "skills", 12),
        "top_missing_skills": top_skills(gaps, "missing_skills", 12),
    }


def top_skills(frame: pd.DataFrame, column: str, limit: int = 12) -> list[dict]:
    """Return frequency records for comma-separated skills."""
    if frame.empty or column not in frame:
        return []
    counts = pd.Series(split_skills(frame[column])).value_counts().head(limit)
    return [{"skill": skill, "count": int(count)} for skill, count in counts.items()]
