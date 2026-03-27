"""Input/output helpers for the rainfall cleaner package.

Provides functions to load raw CSV files, save cleaned DataFrames, and write
descriptive-statistics summaries to disk.
"""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)


def load_raw(path: Path) -> pd.DataFrame:
    """Load a raw rainfall CSV file into a DataFrame.

    All columns are loaded with their default inferred dtypes; subsequent
    cleaning steps handle type conversion explicitly.

    Args:
        path: Path to the raw CSV file.

    Returns:
        A DataFrame containing all rows and columns from the CSV.

    Raises:
        FileNotFoundError: If ``path`` does not exist.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path}")

    df = pd.read_csv(path)
    logger.info("load_raw: loaded %d row(s) from '%s'.", len(df), path)
    return df


def save_cleaned(df: pd.DataFrame, path: Path) -> None:
    """Save a cleaned DataFrame as a CSV file.

    Creates any missing parent directories before writing.

    Args:
        df: Cleaned DataFrame to persist.
        path: Destination file path (including filename).
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    logger.info("save_cleaned: wrote %d row(s) to '%s'.", len(df), path)


def save_summary(df: pd.DataFrame, path: Path) -> None:
    """Write descriptive statistics of a DataFrame to a plain-text file.

    Uses ``df.describe(include='all')`` to capture stats for every column.
    Creates any missing parent directories before writing.

    Args:
        df: DataFrame whose statistics to summarise.
        path: Destination file path for the summary text.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    summary_text = df.describe(include="all").to_string()
    path.write_text(summary_text, encoding="utf-8")
    logger.info("save_summary: wrote summary to '%s'.", path)
