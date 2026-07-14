"""
similarity.py

Calculate resume-job similarity using TF-IDF and Cosine Similarity.
"""

from __future__ import annotations

import logging
from typing import Dict, List

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity, linear_kernel

from src.skill_extractor import (
    extract_skills,
    calculate_skill_match,
)

# -----------------------------------------------------
# Logging
# -----------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


# -----------------------------------------------------
# TF-IDF Similarity
# -----------------------------------------------------

def calculate_similarity(
    resume_text: str,
    job_text: str,
) -> float:
    """
    Calculate cosine similarity between
    resume and job description.
    """

    if not resume_text.strip():
        return 0.0

    if not job_text.strip():
        return 0.0

    vectorizer = TfidfVectorizer()

    matrix = vectorizer.fit_transform(
        [
            resume_text,
            job_text,
        ]
    )

    similarity = cosine_similarity(
        matrix[0:1],
        matrix[1:2],
    )[0][0]

    return round(
        similarity * 100,
        2,
    )


# -----------------------------------------------------
# Final Weighted Score
# -----------------------------------------------------

def calculate_final_score(
    similarity_score: float,
    skill_match_score: float,
    similarity_weight: float = 0.7,
    skill_weight: float = 0.3,
) -> float:
    """
    Final weighted score.

    Default

    70% Similarity

    30% Skill Match
    """

    final_score = (

        similarity_score * similarity_weight

        +

        skill_match_score * skill_weight

    )

    return round(
        final_score,
        2,
    )


# -----------------------------------------------------
# Score One Resume Against All Jobs
# -----------------------------------------------------

def score_resume_against_jobs(
    resume_row: pd.Series,
    jobs_df: pd.DataFrame,
) -> List[Dict]:
    """
    Compare one resume against
    every job description.
    """

    results = []

    candidate = resume_row["candidate"]

    resume_text = resume_row[
        "cleaned_resume"
    ]

    resume_skills = extract_skills(
        resume_text
    )

    for _, job in jobs_df.iterrows():

        job_title = job["job_title"]

        job_text = job[
            "cleaned_job_description"
        ]

        similarity = calculate_similarity(
            resume_text,
            job_text,
        )

        required_skills = extract_skills(
            job_text
        )

        skill_match = calculate_skill_match(
            resume_skills,
            required_skills,
        )

        final_score = calculate_final_score(
            similarity,
            skill_match,
        )

        results.append(

            {

                "candidate": candidate,

                "job_title": job_title,

                "similarity": similarity,

                "skill_match": skill_match,

                "final_score": final_score,

            }

        )

    logger.info(
        "%s scored against %d jobs.",
        candidate,
        len(results),
    )

    return results


# -----------------------------------------------------
# Vectorized Best Job Matches
# -----------------------------------------------------

def find_best_job_matches(
    resumes_df: pd.DataFrame,
    jobs_df: pd.DataFrame,
) -> List[Dict]:
    """
    Find the best matching job for each resume in one shared TF-IDF space.
    This avoids creating millions of resume-job score rows.
    """

    resume_texts = (
        resumes_df["cleaned_resume"]
        .fillna("")
        .astype(str)
        .tolist()
    )

    job_texts = (
        jobs_df["cleaned_job_description"]
        .fillna("")
        .astype(str)
        .tolist()
    )

    if not resume_texts or not job_texts:
        return []

    vectorizer = TfidfVectorizer(
        stop_words="english",
        max_features=20000,
    )

    matrix = vectorizer.fit_transform(
        resume_texts + job_texts
    )

    resume_matrix = matrix[: len(resume_texts)]
    job_matrix = matrix[len(resume_texts):]

    similarity_matrix = linear_kernel(
        resume_matrix,
        job_matrix,
    )

    best_job_indexes = similarity_matrix.argmax(axis=1)
    best_scores = similarity_matrix.max(axis=1)

    matches = []

    for resume_index, job_index in enumerate(best_job_indexes):
        resume_row = resumes_df.iloc[resume_index]
        job_row = jobs_df.iloc[int(job_index)]

        matches.append(
            {
                "candidate": resume_row.get("candidate", ""),
                "job_title": job_row.get("job_title", ""),
                "similarity_score": round(
                    float(best_scores[resume_index]),
                    4,
                ),
                "resume_text": resume_row.get("cleaned_resume", ""),
                "job_text": job_row.get("cleaned_job_description", ""),
            }
        )

    logger.info(
        "Found best job matches for %d resumes.",
        len(matches),
    )

    return matches


# -----------------------------------------------------
# Top Matching Job
# -----------------------------------------------------

def best_job_match(
    scores: List[Dict]
) -> Dict:
    """
    Return highest scoring job.
    """

    if not scores:
        return {}

    return max(
        scores,
        key=lambda x: x["final_score"],
    )


# -----------------------------------------------------
# Top N Jobs
# -----------------------------------------------------

def top_matches(
    scores: List[Dict],
    top_n: int = 5,
) -> List[Dict]:

    return sorted(

        scores,

        key=lambda x: x["final_score"],

        reverse=True,

    )[:top_n]


# -----------------------------------------------------
# Convert Scores To DataFrame
# -----------------------------------------------------

def scores_dataframe(
    scores: List[Dict]
) -> pd.DataFrame:

    return pd.DataFrame(scores)


# -----------------------------------------------------
# Example
# -----------------------------------------------------

if __name__ == "__main__":

    resume = """

    Python

    SQL

    Docker

    Git

    Flask

    Machine Learning

    """

    job = """

    Python Developer

    Required Skills

    Python

    SQL

    Flask

    Docker

    Git

    """

    similarity = calculate_similarity(
        resume,
        job,
    )

    print("Similarity")

    print(similarity)
