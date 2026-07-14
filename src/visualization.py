"""
visualization.py

Visualization utilities for Resume Screening System
"""

from __future__ import annotations

import logging
from pathlib import Path
from collections import Counter

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
from wordcloud import WordCloud

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


# -------------------------------------------------------
# Create Output Folder
# -------------------------------------------------------

def create_output_folder(output_path: Path):

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )


# -------------------------------------------------------
# Candidate Ranking Bar Chart
# -------------------------------------------------------

def save_similarity_chart(
    ranking_df: pd.DataFrame,
    output_path: Path,
) -> None:

    if ranking_df.empty:
        logger.warning("Ranking dataframe is empty.")
        return

    create_output_folder(output_path)

    plt.figure(figsize=(12, 6))

    chart_data = ranking_df.head(20).copy()

    plt.barh(
        chart_data["candidate"].astype(str),
        chart_data["final_score"],
    )

    plt.gca().invert_yaxis()

    plt.title(
        "Candidate Ranking"
    )

    plt.xlabel(
        "Candidate"
    )

    plt.ylabel(
        "Final Score"
    )

    plt.tight_layout()

    plt.savefig(
        output_path,
        dpi=300
    )

    plt.close()

    logger.info(
        "Similarity chart saved."
    )


# -------------------------------------------------------
# Histogram
# -------------------------------------------------------

def save_score_distribution(
    ranking_df: pd.DataFrame,
    output_path: Path,
) -> None:

    if ranking_df.empty:
        return

    create_output_folder(output_path)

    plt.figure(figsize=(10,5))

    plt.hist(
        ranking_df["final_score"],
        bins=10
    )

    plt.title(
        "Candidate Score Distribution"
    )

    plt.xlabel(
        "Final Score"
    )

    plt.ylabel(
        "Count"
    )

    plt.tight_layout()

    plt.savefig(
        output_path,
        dpi=300
    )

    plt.close()


# -------------------------------------------------------
# Pie Chart
# -------------------------------------------------------

def save_skill_match_pie(
    matched_count: int,
    missing_count: int,
    output_path: Path,
):

    create_output_folder(output_path)

    plt.figure(figsize=(6,6))

    plt.pie(
        [matched_count, missing_count],
        labels=[
            "Matched",
            "Missing"
        ],
        autopct="%1.1f%%",
        startangle=90
    )

    plt.title(
        "Skill Match"
    )

    plt.savefig(
        output_path,
        dpi=300
    )

    plt.close()


# -------------------------------------------------------
# Top Skills Frequency
# -------------------------------------------------------

def save_skill_frequency_chart(
    skill_rows: pd.DataFrame,
    output_path: Path,
    top_n: int = 20,
):

    if skill_rows.empty:
        return

    counter = Counter()

    for skills in skill_rows["skills"]:

        for skill in str(skills).split(","):

            skill = skill.strip()

            if skill:
                counter[skill] += 1

    top = counter.most_common(top_n)

    if not top:
        return

    labels = [x[0] for x in top]

    values = [x[1] for x in top]

    create_output_folder(output_path)

    plt.figure(figsize=(12,6))

    plt.barh(
        labels,
        values
    )

    plt.title(
        "Top Skills"
    )

    plt.xlabel(
        "Frequency"
    )

    plt.tight_layout()

    plt.savefig(
        output_path,
        dpi=300
    )

    plt.close()
    # -------------------------------------------------------
# Word Cloud
# -------------------------------------------------------

def save_wordcloud(
    skill_rows: pd.DataFrame,
    output_path: Path,
) -> None:
    """
    Generate a word cloud from extracted skills.
    """

    if skill_rows.empty:
        logger.warning("Skill dataframe is empty.")
        return

    create_output_folder(output_path)

    text = " ".join(
        skill_rows["skills"]
        .fillna("")
        .astype(str)
        .tolist()
    )

    if not text.strip():
        logger.warning("No skills found for word cloud.")
        return

    wc = WordCloud(
        width=1200,
        height=600,
        background_color="white",
        collocations=False,
    ).generate(text)

    plt.figure(figsize=(12, 6))

    plt.imshow(
        wc,
        interpolation="bilinear"
    )

    plt.axis("off")

    plt.title(
        "Most Common Skills"
    )

    plt.tight_layout()

    plt.savefig(
        output_path,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    logger.info(
        "Word cloud saved."
    )


# -------------------------------------------------------
# Top Candidates Chart
# -------------------------------------------------------

def save_top_candidates_chart(
    ranking_df: pd.DataFrame,
    output_path: Path,
    top_n: int = 10,
) -> None:
    """
    Plot Top N candidates.
    """

    if ranking_df.empty:
        logger.warning("Ranking dataframe is empty.")
        return

    create_output_folder(output_path)

    top = ranking_df.nlargest(
        top_n,
        "final_score"
    )

    plt.figure(figsize=(12, 6))

    plt.bar(
        top["candidate"],
        top["final_score"]
    )

    plt.xticks(
        rotation=45,
        ha="right"
    )

    plt.xlabel(
        "Candidate"
    )

    plt.ylabel(
        "Final Score"
    )

    plt.title(
        f"Top {top_n} Candidates"
    )

    plt.tight_layout()

    plt.savefig(
        output_path,
        dpi=300
    )

    plt.close()

    logger.info(
        "Top candidate chart saved."
    )


# -------------------------------------------------------
# Similarity Comparison Chart
# -------------------------------------------------------

def save_similarity_comparison(
    ranking_df: pd.DataFrame,
    output_path: Path,
) -> None:
    """
    Compare Similarity vs Skill Match.
    """

    if ranking_df.empty:
        logger.warning("Ranking dataframe is empty.")
        return

    create_output_folder(output_path)

    plt.figure(figsize=(12, 6))

    chart_data = ranking_df.head(20).copy()

    x = range(len(chart_data))

    width = 0.35

    plt.bar(
        [i - width / 2 for i in x],
        chart_data["similarity"],
        width=width,
        label="Similarity"
    )

    plt.bar(
        [i + width / 2 for i in x],
        chart_data["skill_match"],
        width=width,
        label="Skill Match"
    )

    plt.xticks(
        x,
        chart_data["candidate"].astype(str),
        rotation=45,
        ha="right"
    )

    plt.xlabel(
        "Candidate"
    )

    plt.ylabel(
        "Score (%)"
    )

    plt.title(
        "Similarity vs Skill Match"
    )

    plt.legend()

    plt.tight_layout()

    plt.savefig(
        output_path,
        dpi=300
    )

    plt.close()

    logger.info(
        "Similarity comparison chart saved."
    )


# -------------------------------------------------------
# Skill Count Distribution
# -------------------------------------------------------

def save_skill_count_chart(
    skill_rows: pd.DataFrame,
    output_path: Path,
) -> None:
    """
    Distribution of extracted skill counts.
    """

    if skill_rows.empty:
        logger.warning("Skill dataframe is empty.")
        return

    create_output_folder(output_path)

    plt.figure(figsize=(10, 5))

    plt.hist(
        skill_rows["skill_count"],
        bins=10
    )

    plt.title(
        "Skill Count Distribution"
    )

    plt.xlabel(
        "Number of Skills"
    )

    plt.ylabel(
        "Frequency"
    )

    plt.tight_layout()

    plt.savefig(
        output_path,
        dpi=300
    )

    plt.close()

    logger.info(
        "Skill count distribution saved."
    )
    # -------------------------------------------------------
# Dashboard Summary
# -------------------------------------------------------

def print_dashboard_summary(
    ranking_df: pd.DataFrame,
) -> None:
    """
    Print dashboard summary statistics.
    """

    if ranking_df.empty:
        logger.warning("Ranking dataframe is empty.")
        return

    print("\n" + "=" * 60)
    print("RESUME SCREENING DASHBOARD")
    print("=" * 60)

    print(f"Total Candidates : {len(ranking_df)}")
    print(f"Highest Score    : {ranking_df['final_score'].max():.2f}")
    print(f"Lowest Score     : {ranking_df['final_score'].min():.2f}")
    print(f"Average Score    : {ranking_df['final_score'].mean():.2f}")

    print("\nTop Candidate")

    top = ranking_df.iloc[0]

    print(f"Candidate : {top['candidate']}")
    print(f"Job Role  : {top['job_title']}")
    print(f"Score     : {top['final_score']:.2f}")

    print("=" * 60)


# -------------------------------------------------------
# Generate All Visualizations
# -------------------------------------------------------

def generate_all_visualizations(
    ranking_df: pd.DataFrame,
    skill_rows: pd.DataFrame,
    output_folder: Path,
) -> None:
    """
    Generate every visualization for the project.
    """

    output_folder.mkdir(
        parents=True,
        exist_ok=True,
    )

    logger.info("Generating visualizations...")

    save_similarity_chart(
        ranking_df,
        output_folder / "similarity_chart.png",
    )

    save_score_distribution(
        ranking_df,
        output_folder / "score_distribution.png",
    )

    save_top_candidates_chart(
        ranking_df,
        output_folder / "top_candidates.png",
    )

    save_similarity_comparison(
        ranking_df,
        output_folder / "similarity_vs_skillmatch.png",
    )

    save_skill_frequency_chart(
        skill_rows,
        output_folder / "top_skills.png",
    )

    save_skill_count_chart(
        skill_rows,
        output_folder / "skill_distribution.png",
    )

    save_wordcloud(
        skill_rows,
        output_folder / "wordcloud.png",
    )

    logger.info("All charts generated successfully.")


# -------------------------------------------------------
# Example
# -------------------------------------------------------

if __name__ == "__main__":

    output = Path("../outputs")

    ranking = pd.DataFrame(
        {
            "candidate": [
                "Candidate_1",
                "Candidate_2",
                "Candidate_3",
            ],
            "job_title": [
                "Python Developer",
                "Data Scientist",
                "ML Engineer",
            ],
            "similarity": [
                91,
                82,
                76,
            ],
            "skill_match": [
                88,
                75,
                71,
            ],
            "final_score": [
                90.1,
                79.9,
                74.5,
            ],
        }
    )

    skills = pd.DataFrame(
        {
            "skills": [
                "python, sql, docker, git",
                "python, pandas, numpy",
                "tensorflow, python, machine learning",
            ],
            "skill_count": [
                4,
                3,
                3,
            ],
        }
    )

    generate_all_visualizations(
        ranking,
        skills,
        output,
    )

    print_dashboard_summary(ranking)
