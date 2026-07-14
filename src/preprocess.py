"""
preprocess.py

Text preprocessing utilities for resumes and job descriptions.
"""

from __future__ import annotations

import logging
import re

import pandas as pd
try:
    import spacy
    from spacy.lang.en.stop_words import STOP_WORDS
except ImportError:
    spacy = None
    STOP_WORDS = set()

# ---------------------------------------------------
# Logging
# ---------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)

# ---------------------------------------------------
# Load spaCy Model
# ---------------------------------------------------

USE_SPACY = False
nlp = None

if USE_SPACY and spacy is not None:
    try:
        nlp = spacy.load("en_core_web_sm")
    except OSError:
        logger.warning(
            "spaCy model 'en_core_web_sm' is not installed. "
            "Falling back to regex preprocessing."
        )

# ---------------------------------------------------
# Regular Expressions
# ---------------------------------------------------

URL_PATTERN = re.compile(r"http\S+|www\.\S+")

EMAIL_PATTERN = re.compile(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
)

PHONE_PATTERN = re.compile(
    r"(\+?\d[\d\s\-()]{8,}\d)"
)

HTML_PATTERN = re.compile(r"<.*?>")

NON_ALPHA_PATTERN = re.compile(r"[^a-zA-Z\s]")

MULTISPACE_PATTERN = re.compile(r"\s+")


# ---------------------------------------------------
# Clean Single Text
# ---------------------------------------------------

def clean_text(text: str) -> str:
    """
    Clean a resume/job description.

    Steps
    -----
    1. Lowercase
    2. Remove HTML
    3. Remove URLs
    4. Remove Emails
    5. Remove Phone Numbers
    6. Remove Numbers
    7. Remove Punctuation
    8. Lemmatization
    9. Stopword Removal
    """

    if not isinstance(text, str):
        return ""

    text = text.lower()

    text = HTML_PATTERN.sub(" ", text)

    text = URL_PATTERN.sub(" ", text)

    text = EMAIL_PATTERN.sub(" ", text)

    text = PHONE_PATTERN.sub(" ", text)

    text = NON_ALPHA_PATTERN.sub(" ", text)

    text = MULTISPACE_PATTERN.sub(" ", text).strip()

    if nlp is None:
        return text

    doc = nlp(text)

    tokens = []

    for token in doc:

        if token.is_space:
            continue

        if token.is_stop:
            continue

        lemma = token.lemma_.strip()

        if not lemma:
            continue

        if lemma in STOP_WORDS:
            continue

        if len(lemma) <= 1:
            continue

        tokens.append(lemma)

    return " ".join(tokens)


# ---------------------------------------------------
# Clean DataFrame Column
# ---------------------------------------------------

def clean_dataframe_column(
    df: pd.DataFrame,
    source_column: str,
    output_column: str,
) -> pd.DataFrame:
    """
    Clean an entire dataframe column.

    Parameters
    ----------
    df : DataFrame

    source_column : str

    output_column : str

    Returns
    -------
    DataFrame
    """

    if source_column not in df.columns:
        raise ValueError(
            f"Column '{source_column}' not found."
        )

    cleaned = df.copy()

    logger.info(
        "Cleaning column '%s'...",
        source_column,
    )

    cleaned[output_column] = (
        cleaned[source_column]
        .fillna("")
        .astype(str)
        .apply(clean_text)
    )

    return cleaned


# ---------------------------------------------------
# Dataset Preparation
# ---------------------------------------------------

def find_column(
    df: pd.DataFrame,
    candidates: list[str],
) -> str:
    """
    Find the first matching column, ignoring case and surrounding spaces.
    """

    normalized_columns = {
        column.strip().lower(): column
        for column in df.columns
    }

    for candidate in candidates:
        column = normalized_columns.get(
            candidate.strip().lower()
        )

        if column:
            return column

    raise ValueError(
        "None of these columns were found: "
        f"{', '.join(candidates)}. "
        "Available columns: "
        f"{', '.join(df.columns)}"
    )


def prepare_resumes(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normalize resume datasets into candidate and cleaned_resume columns.
    """

    candidate_column = find_column(
        df,
        ["candidate", "ID", "resume_id"],
    )

    resume_column = find_column(
        df,
        ["resume_text", "Resume_str", "Resume", "text"],
    )

    prepared = df.copy()
    prepared["candidate"] = prepared[candidate_column].astype(str)

    return clean_dataframe_column(
        prepared,
        resume_column,
        "cleaned_resume",
    )


def prepare_jobs(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normalize job datasets into job_title and cleaned_job_description columns.
    """

    title_column = find_column(
        df,
        ["job_title", "title", "position"],
    )

    description_column = find_column(
        df,
        ["job_description", "description", "job_desc"],
    )

    prepared = df.copy()
    prepared["job_title"] = prepared[title_column].astype(str)

    return clean_dataframe_column(
        prepared,
        description_column,
        "cleaned_job_description",
    )


# ---------------------------------------------------
# Remove Empty Rows
# ---------------------------------------------------

def remove_empty_text(
    df: pd.DataFrame,
    column: str,
) -> pd.DataFrame:
    """
    Remove rows where cleaned text is empty.
    """

    before = len(df)

    df = df[df[column].str.strip() != ""]

    after = len(df)

    logger.info(
        "Removed %d empty rows.",
        before - after,
    )

    return df


# ---------------------------------------------------
# Text Statistics
# ---------------------------------------------------

def text_statistics(
    df: pd.DataFrame,
    column: str,
) -> pd.DataFrame:
    """
    Add text length statistics.
    """

    stats = df.copy()

    stats["character_count"] = (
        stats[column]
        .astype(str)
        .str.len()
    )

    stats["word_count"] = (
        stats[column]
        .astype(str)
        .str.split()
        .str.len()
    )

    return stats


# ---------------------------------------------------
# Example
# ---------------------------------------------------

if __name__ == "__main__":

    sample = """
    John Doe
    Python Developer

    Email: john@gmail.com

    Phone: +91 9876543210

    Skills:
    Python, SQL, Machine Learning,
    Flask, Docker

    Experience:
    3 years

    https://github.com/john
    """

    print("Original:\n")
    print(sample)

    print("\nCleaned:\n")
    print(clean_text(sample))
