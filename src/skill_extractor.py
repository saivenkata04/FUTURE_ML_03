"""
skill_extractor.py

Extract technical skills from resumes and job descriptions.
"""

from __future__ import annotations

import logging
import re
from typing import Dict, List, Set

import pandas as pd

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)

# ----------------------------------------------------
# Skill Dictionary
# ----------------------------------------------------

TECHNICAL_SKILLS = {

    # Programming Languages
    "python",
    "java",
    "c",
    "c++",
    "c#",
    "javascript",
    "typescript",
    "php",
    "ruby",
    "go",
    "golang",
    "rust",
    "kotlin",
    "swift",
    "r",
    "scala",

    # Database
    "sql",
    "mysql",
    "postgresql",
    "sqlite",
    "oracle",
    "mongodb",
    "redis",
    "firebase",

    # Data Science
    "numpy",
    "pandas",
    "matplotlib",
    "seaborn",
    "scipy",
    "scikit-learn",
    "sklearn",
    "tensorflow",
    "keras",
    "pytorch",
    "opencv",

    # Machine Learning
    "machine learning",
    "deep learning",
    "artificial intelligence",
    "nlp",
    "computer vision",

    # Frameworks
    "flask",
    "django",
    "fastapi",
    "spring",
    "spring boot",
    "react",
    "angular",
    "vue",
    "nextjs",
    "nodejs",
    "express",

    # Cloud
    "aws",
    "azure",
    "gcp",

    # DevOps
    "docker",
    "kubernetes",
    "jenkins",
    "git",
    "github",
    "gitlab",

    # BI
    "power bi",
    "tableau",
    "excel",

    # Operating Systems
    "linux",
    "windows",

    # Others
    "rest api",
    "graphql",
    "hibernate",
    "jpa",
    "maven",
    "gradle",
    "html",
    "css",
    "bootstrap",
    "tailwind",
    "streamlit"
}


# ----------------------------------------------------
# Normalize Text
# ----------------------------------------------------

def normalize_text(text: str) -> str:

    if not isinstance(text, str):
        return ""

    text = text.lower()

    text = re.sub(r"[^a-z0-9+#.\-\s]", " ", text)

    text = re.sub(r"\s+", " ", text)

    return text.strip()


# ----------------------------------------------------
# Extract Skills
# ----------------------------------------------------

def extract_skills(text: str) -> Set[str]:
    """
    Returns a set of skills detected in text.
    """

    text = normalize_text(text)

    found = set()

    for skill in TECHNICAL_SKILLS:

        pattern = r"\b" + re.escape(skill) + r"\b"

        if re.search(pattern, text):

            found.add(skill)

    return found


# ----------------------------------------------------
# Skill Match Percentage
# ----------------------------------------------------

def calculate_skill_match(
    resume_skills: Set[str],
    job_skills: Set[str],
) -> float:

    if len(job_skills) == 0:
        return 0.0

    matched = resume_skills & job_skills

    return round(
        len(matched) / len(job_skills) * 100,
        2,
    )


# ----------------------------------------------------
# Missing Skills
# ----------------------------------------------------

def missing_skills(
    resume_skills: Set[str],
    job_skills: Set[str],
) -> Set[str]:

    return job_skills - resume_skills


# ----------------------------------------------------
# Build Skill Rows
# ----------------------------------------------------

def build_skill_rows(
    df: pd.DataFrame,
    id_column: str,
    text_column: str,
    source: str,
) -> List[Dict]:

    rows = []

    for _, row in df.iterrows():

        skills = extract_skills(
            row[text_column]
        )

        rows.append({

            "source": source,

            "id": row[id_column],

            "skills": ", ".join(
                sorted(skills)
            ),

            "skill_count": len(skills),

        })

    logger.info(
        "%d %s skill records created.",
        len(rows),
        source,
    )

    return rows


# ----------------------------------------------------
# Candidate Skill Summary
# ----------------------------------------------------

def summarize_skills(
    skill_rows: List[Dict]
) -> pd.DataFrame:

    return pd.DataFrame(skill_rows)


# ----------------------------------------------------
# Example
# ----------------------------------------------------

if __name__ == "__main__":

    sample = """
    Python SQL Machine Learning
    Docker Git Flask AWS
    """

    skills = extract_skills(sample)

    print("Detected Skills")

    print(sorted(skills))