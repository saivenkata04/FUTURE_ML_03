"""
data_loader.py

Utility functions for loading, validating, and saving CSV files.
"""

from pathlib import Path
import logging
import pandas as pd

# ---------------------------------------------------
# Logging Configuration
# ---------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)


# ---------------------------------------------------
# Load CSV
# ---------------------------------------------------

def load_csv(file_path: Path) -> pd.DataFrame:
    """
    Load a CSV file into a pandas DataFrame.

    Parameters
    ----------
    file_path : Path
        Path to the CSV file.

    Returns
    -------
    pd.DataFrame
        Loaded dataframe.

    Raises
    ------
    FileNotFoundError
        If file does not exist.

    ValueError
        If file is empty.

    Exception
        For any other reading error.
    """

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"CSV file not found:\n{file_path}"
        )

    try:

        df = pd.read_csv(file_path)

        if df.empty:
            raise ValueError(
                f"{file_path.name} is empty."
            )

        logger.info(
            "Loaded %s (%d rows, %d columns)",
            file_path.name,
            df.shape[0],
            df.shape[1],
        )

        return df

    except pd.errors.EmptyDataError:

        raise ValueError(
            f"{file_path.name} contains no data."
        )

    except Exception as e:

        logger.exception("Failed to load CSV.")

        raise Exception(
            f"Unable to load {file_path.name}\n{e}"
        )


# ---------------------------------------------------
# Save CSV
# ---------------------------------------------------

def save_csv(df: pd.DataFrame, output_path: Path) -> None:
    """
    Save dataframe to CSV.

    Parameters
    ----------
    df : pd.DataFrame
        Dataframe to save.

    output_path : Path
        Output CSV path.
    """

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    try:

        df.to_csv(output_path, index=False)

        logger.info(
            "Saved %s",
            output_path.name,
        )

    except Exception as e:

        logger.exception("Unable to save CSV.")

        raise Exception(
            f"Error saving {output_path.name}\n{e}"
        )


# ---------------------------------------------------
# Validate Required Columns
# ---------------------------------------------------

def validate_columns(
    df: pd.DataFrame,
    required_columns: list,
) -> None:
    """
    Check whether dataframe contains required columns.

    Parameters
    ----------
    df : pd.DataFrame

    required_columns : list

    Raises
    ------
    ValueError
    """

    missing = [
        col
        for col in required_columns
        if col not in df.columns
    ]

    if missing:

        raise ValueError(
            f"Missing columns: {missing}"
        )


# ---------------------------------------------------
# Remove Duplicate Rows
# ---------------------------------------------------

def remove_duplicates(
    df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Remove duplicate records.
    """

    before = len(df)

    df = df.drop_duplicates()

    after = len(df)

    logger.info(
        "Removed %d duplicate rows.",
        before - after,
    )

    return df


# ---------------------------------------------------
# Remove Missing Values
# ---------------------------------------------------

def remove_missing_values(
    df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Remove rows with missing values.
    """

    before = len(df)

    df = df.dropna()

    after = len(df)

    logger.info(
        "Removed %d rows containing null values.",
        before - after,
    )

    return df


# ---------------------------------------------------
# Add Candidate IDs
# ---------------------------------------------------

def add_candidate_ids(
    df: pd.DataFrame,
    column_name: str = "candidate",
) -> pd.DataFrame:
    """
    Add Candidate_1, Candidate_2...

    Returns
    -------
    DataFrame
    """

    df = df.copy()

    df[column_name] = [
        f"Candidate_{i+1}"
        for i in range(len(df))
    ]

    return df


# ---------------------------------------------------
# Preview Dataset
# ---------------------------------------------------

def dataset_summary(df: pd.DataFrame) -> None:
    """
    Print dataframe summary.
    """

    print("\nShape")

    print(df.shape)

    print("\nColumns")

    print(df.columns.tolist())

    print("\nMissing Values")

    print(df.isnull().sum())

    print("\nFirst Five Rows")

    print(df.head())


# ---------------------------------------------------
# Example Run
# ---------------------------------------------------

if __name__ == "__main__":

    ROOT = Path(__file__).resolve().parents[1]

    resume_path = ROOT / "data" / "raw" / "Resume.csv"

    try:

        resumes = load_csv(resume_path)

        dataset_summary(resumes)

    except Exception as e:

        print(e)