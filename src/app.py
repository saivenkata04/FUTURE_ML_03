from pathlib import Path
import logging
import sys

import pandas as pd

if __package__ is None or __package__ == "":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.data_loader import load_csv, save_csv
from src.preprocess import prepare_jobs, prepare_resumes
from src.skill_extractor import build_skill_rows, calculate_skill_match, extract_skills
from src.similarity import find_best_job_matches
from src.ranking import rank_candidates
from src.visualization import generate_all_visualizations


# --------------------------------------------------
# Logging Configuration
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# Project Paths
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
OUTPUT_DIR = ROOT / "outputs"

RESUME_FILE = RAW_DIR / "Resume.csv"
JOB_FILE = RAW_DIR / "monster_com-job_sample.csv"


# --------------------------------------------------
# Create Required Folders
# --------------------------------------------------

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# Main Screening Function
# --------------------------------------------------

def screen_resumes(
    resumes_path: Path = RESUME_FILE,
    jobs_path: Path = JOB_FILE,
) -> pd.DataFrame:

    logger.info("Loading datasets...")

    resumes = load_csv(resumes_path)
    jobs = load_csv(jobs_path)

    # -----------------------------
    # Clean Text
    # -----------------------------

    logger.info("Cleaning resume text...")

    cleaned_resumes = prepare_resumes(resumes)

    logger.info("Cleaning job descriptions...")

    cleaned_jobs = prepare_jobs(jobs)

    # -----------------------------
    # Save Cleaned Files
    # -----------------------------

    save_csv(
        cleaned_resumes[["candidate", "cleaned_resume"]],
        PROCESSED_DIR / "cleaned_resumes.csv",
    )

    save_csv(
        cleaned_jobs[
            ["job_title", "cleaned_job_description"]
        ],
        PROCESSED_DIR / "cleaned_jobs.csv",
    )

    # -----------------------------
    # Skill Extraction
    # -----------------------------

    logger.info("Extracting skills...")

    skill_rows = []

    skill_rows.extend(
        build_skill_rows(
            cleaned_resumes,
            "candidate",
            "cleaned_resume",
            "resume"
        )
    )

    skill_rows.extend(
        build_skill_rows(
            cleaned_jobs,
            "job_title",
            "cleaned_job_description",
            "job"
        )
    )

    # -----------------------------
    # Resume Screening
    # -----------------------------

    logger.info("Calculating similarity...")

    scores = find_best_job_matches(cleaned_resumes, cleaned_jobs)
    skill_gaps = []

    for score_row in scores:
        candidate_skills = extract_skills(score_row.pop("resume_text", ""))
        required_skills = extract_skills(score_row.pop("job_text", ""))
        matched_skills = sorted(candidate_skills & required_skills)
        missing_skills = sorted(required_skills - candidate_skills)

        score_row["similarity"] = round(score_row["similarity_score"] * 100, 2)
        score_row["skill_match"] = calculate_skill_match(
            candidate_skills,
            required_skills,
        )
        score_row["final_score"] = round(
            score_row["similarity"] * 0.7 + score_row["skill_match"] * 0.3,
            2,
        )
        score_row["matched_skills"] = ", ".join(matched_skills)
        score_row["missing_skills"] = ", ".join(missing_skills)

        skill_gaps.append(
            {
                "candidate": score_row["candidate"],
                "job_title": score_row["job_title"],
                "missing_skills": ", ".join(missing_skills),
            }
        )

    # -----------------------------
    # Ranking
    # -----------------------------

    logger.info("Ranking candidates...")

    ranking = rank_candidates(scores)

    # -----------------------------
    # Save Outputs
    # -----------------------------

    skill_rows_df = pd.DataFrame(skill_rows)

    save_csv(skill_rows_df, PROCESSED_DIR / "extracted_skills.csv")

    save_csv(
        pd.DataFrame(scores),
        OUTPUT_DIR / "candidate_scores.csv",
    )

    save_csv(
        ranking,
        OUTPUT_DIR / "ranking.csv",
    )

    save_csv(
        pd.DataFrame(skill_gaps),
        OUTPUT_DIR / "skill_gap_report.csv",
    )

    generate_all_visualizations(ranking, skill_rows_df, OUTPUT_DIR)

    logger.info("Resume screening completed successfully.")

    return ranking


# --------------------------------------------------
# Entry Point
# --------------------------------------------------

if __name__ == "__main__":

    try:

        ranking = screen_resumes()

        if ranking.empty:
            print("\nNo ranking generated.\n")
        else:
            print("\nTop Candidates:\n")
            print(ranking.head(10))

    except Exception as e:

        logger.exception("Application failed.")
        print(f"\nERROR: {e}\n")
