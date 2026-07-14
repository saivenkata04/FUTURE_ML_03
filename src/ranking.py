"""
ranking.py

Candidate ranking utilities.
"""

from __future__ import annotations

import logging
from typing import Dict, List

import pandas as pd

# ---------------------------------------------------
# Logging
# ---------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


# ---------------------------------------------------
# Rank Candidates
# ---------------------------------------------------

def rank_candidates(scores: List[Dict]) -> pd.DataFrame:
    """
    Select the highest scoring job for every candidate
    and rank candidates by final score.

    Parameters
    ----------
    scores : List[Dict]

    Returns
    -------
    pd.DataFrame
    """

    if not scores:
        logger.warning("No scores available.")
        return pd.DataFrame()

    df = pd.DataFrame(scores)

    # Keep best matching job for each candidate

    idx = df.groupby("candidate")["final_score"].idxmax()

    ranking = df.loc[idx].copy()

    ranking = ranking.sort_values(
        by="final_score",
        ascending=False
    )

    ranking.reset_index(
        drop=True,
        inplace=True
    )

    ranking["rank"] = ranking.index + 1

    columns = [
        "rank",
        "candidate",
        "job_title",
        "similarity",
        "skill_match",
        "final_score",
        "matched_skills",
        "missing_skills"
    ]

    columns = [
        col
        for col in columns
        if col in ranking.columns
    ]

    ranking = ranking[columns]

    logger.info(
        "Ranked %d candidates.",
        len(ranking)
    )

    return ranking


# ---------------------------------------------------
# Top Candidates
# ---------------------------------------------------

def top_candidates(
    ranking_df: pd.DataFrame,
    top_n: int = 10,
) -> pd.DataFrame:
    """
    Return top N candidates.
    """

    if ranking_df.empty:
        return ranking_df

    return ranking_df.head(top_n)


# ---------------------------------------------------
# Candidate Lookup
# ---------------------------------------------------

def candidate_report(
    ranking_df: pd.DataFrame,
    candidate_name: str,
) -> pd.DataFrame:
    """
    Return a single candidate report.
    """

    if ranking_df.empty:
        return ranking_df

    return ranking_df[
        ranking_df["candidate"] == candidate_name
    ]


# ---------------------------------------------------
# Score Statistics
# ---------------------------------------------------

def score_statistics(
    ranking_df: pd.DataFrame,
) -> Dict:
    """
    Calculate score statistics.
    """

    if ranking_df.empty:

        return {}

    return {

        "total_candidates":
            len(ranking_df),

        "highest_score":
            float(
                ranking_df["final_score"].max()
            ),

        "lowest_score":
            float(
                ranking_df["final_score"].min()
            ),

        "average_score":
            round(
                ranking_df["final_score"].mean(),
                2,
            ),

        "median_score":
            round(
                ranking_df["final_score"].median(),
                2,
            ),

    }


# ---------------------------------------------------
# Filter by Score
# ---------------------------------------------------

def filter_candidates(
    ranking_df: pd.DataFrame,
    minimum_score: float,
) -> pd.DataFrame:
    """
    Return candidates above
    the specified score.
    """

    if ranking_df.empty:
        return ranking_df

    return ranking_df[
        ranking_df["final_score"] >= minimum_score
    ]


# ---------------------------------------------------
# Save Ranking
# ---------------------------------------------------

def ranking_to_dataframe(
    scores: List[Dict],
) -> pd.DataFrame:
    """
    Convert score list to DataFrame.
    """

    return pd.DataFrame(scores)


# ---------------------------------------------------
# Example
# ---------------------------------------------------

if __name__ == "__main__":

    sample_scores = [

        {
            "candidate": "Candidate_1",
            "job_title": "Python Developer",
            "similarity": 91,
            "skill_match": 85,
            "final_score": 89.2,
            "matched_skills": "python, sql",
            "missing_skills": "docker"
        },

        {
            "candidate": "Candidate_1",
            "job_title": "Data Scientist",
            "similarity": 82,
            "skill_match": 70,
            "final_score": 78.4,
            "matched_skills": "python",
            "missing_skills": "tensorflow"
        },

        {
            "candidate": "Candidate_2",
            "job_title": "Python Developer",
            "similarity": 95,
            "skill_match": 90,
            "final_score": 93.5,
            "matched_skills": "python, sql, docker",
            "missing_skills": ""
        }

    ]

    ranking = rank_candidates(sample_scores)

    print(ranking)

    print()

    print(score_statistics(ranking))