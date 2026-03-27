"""Core cleaning pipeline for rainfall data.

Provides functions to sanitize text columns, parse dates, normalize numeric
values, and deduplicate rows in a pandas DataFrame.
"""

from __future__ import annotations

import logging

import pandas as pd

logger = logging.getLogger(__name__)


def clean_text_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Strip whitespace from all object columns and title-case the Region column.

    Args:
        df: Raw DataFrame containing at least a ``Region`` column.

    Returns:
        A new DataFrame with whitespace stripped from every string column and
        the ``Region`` column converted to title case (e.g. ``north`` -> ``North``).
    """
    df = df.copy()
    obj_cols = df.select_dtypes(include="object").columns
    for col in obj_cols:
        df[col] = df[col].astype(str).str.strip()
        logger.debug("Stripped whitespace from column '%s'.", col)

    if "Region" in df.columns:
        df["Region"] = df["Region"].str.title()
        logger.debug("Title-cased 'Region' column.")

    return df


def parse_dates(df: pd.DataFrame, col: str) -> pd.DataFrame:
    """Parse a date column and drop rows where parsing fails.

    Uses ``pd.to_datetime`` with ``errors='coerce'`` so that unparseable
    values become ``NaT``; those rows are then removed.

    Args:
        df: DataFrame containing the column to parse.
        col: Name of the column that holds raw date strings.

    Returns:
        A new DataFrame with an additional ``Date_parsed`` column (datetime64)
        and all rows that could not be parsed removed.

    Raises:
        KeyError: If ``col`` is not present in ``df``.
    """
    if col not in df.columns:
        raise KeyError(f"Column '{col}' not found in DataFrame.")

    df = df.copy()
    parsed_col = "Date_parsed"
    df[parsed_col] = pd.to_datetime(df[col], errors="coerce")

    before = len(df)
    df = df[df[parsed_col].notna()].copy()
    dropped = before - len(df)
    logger.info("parse_dates: dropped %d row(s) with unparseable dates.", dropped)

    return df


def normalize_numeric(df: pd.DataFrame, col: str) -> pd.DataFrame:
    """Normalize a numeric column by fixing European decimals and imputing NaN.

    Replaces comma decimal separators with dots, strips spaces, converts to
    ``float``, and fills any remaining ``NaN`` values with the column median.
    The result is stored in a new column named ``<col>_norm``.

    Args:
        df: DataFrame containing the column to normalize.
        col: Name of the column with raw numeric strings.

    Returns:
        A new DataFrame with an extra ``<col>_norm`` column containing
        cleaned, fully-populated float values.

    Raises:
        KeyError: If ``col`` is not present in ``df``.
    """
    if col not in df.columns:
        raise KeyError(f"Column '{col}' not found in DataFrame.")

    df = df.copy()
    norm_col = f"{col}_norm"
    df[norm_col] = (
        df[col]
        .astype(str)
        .str.replace(",", ".", regex=False)
        .str.replace(" ", "", regex=False)
    )
    df[norm_col] = pd.to_numeric(df[norm_col], errors="coerce")

    median_val = df[norm_col].median(skipna=True)
    nan_count = df[norm_col].isna().sum()
    df[norm_col] = df[norm_col].fillna(median_val)
    logger.info(
        "normalize_numeric: imputed %d NaN value(s) in '%s' with median %.4f.",
        nan_count,
        col,
        median_val,
    )

    return df


def deduplicate(df: pd.DataFrame, subset: list[str]) -> pd.DataFrame:
    """Remove duplicate rows based on a composite key.

    Keeps the first occurrence of each duplicated key combination.

    Args:
        df: DataFrame to deduplicate.
        subset: List of column names that define the composite key.

    Returns:
        A new DataFrame with duplicate rows removed and the index reset.

    Raises:
        KeyError: If any column in ``subset`` is not present in ``df``.
    """
    missing = [c for c in subset if c not in df.columns]
    if missing:
        raise KeyError(f"Columns not found in DataFrame: {missing}")

    before = len(df)
    df = df.drop_duplicates(subset=subset, keep="first").reset_index(drop=True)
    dropped = before - len(df)
    logger.info("deduplicate: removed %d duplicate row(s).", dropped)

    return df
