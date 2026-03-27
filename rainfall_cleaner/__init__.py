"""rainfall_cleaner — production-ready pipeline for cleaning messy rainfall CSV data.

Public API
----------
The primary entry point is :func:`clean_rainfall`, which runs the full
load → clean → save pipeline and returns the cleaned :class:`pandas.DataFrame`.

Example::

    from pathlib import Path
    from rainfall_cleaner import clean_rainfall

    cleaned = clean_rainfall(
        input_path=Path("data/messy_rainfall.csv"),
        output_dir=Path("results"),
    )
    print(cleaned.head())
"""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

from rainfall_cleaner.cleaning import (
    clean_text_columns,
    deduplicate,
    normalize_numeric,
    parse_dates,
)
from rainfall_cleaner.io import load_raw, save_cleaned, save_summary
from rainfall_cleaner.plotting import plot_rainfall

__all__ = [
    "clean_rainfall",
    "clean_text_columns",
    "parse_dates",
    "normalize_numeric",
    "deduplicate",
    "load_raw",
    "save_cleaned",
    "save_summary",
    "plot_rainfall",
]

logger = logging.getLogger(__name__)


def clean_rainfall(input_path: Path, output_dir: Path) -> pd.DataFrame:
    """Full pipeline: load -> clean -> save.  Returns the cleaned DataFrame.

    Steps performed:

    1. Load raw CSV from ``input_path``.
    2. Strip whitespace and title-case text columns.
    3. Parse the ``Date`` column; drop rows that cannot be parsed.
    4. Normalize the ``Rainfall(mm)`` column (comma decimals, NaN imputation).
    5. Deduplicate on ``(Date_parsed, Region)``.
    6. Select and rename final columns; sort by date then region.
    7. Save ``cleaned_rainfall.csv`` and ``summary.txt`` to ``output_dir``.

    Args:
        input_path: Path to the raw messy CSV file.
        output_dir: Directory where output files will be written.
            Created automatically if it does not exist.

    Returns:
        The cleaned :class:`pandas.DataFrame` with columns
        ``Date``, ``Region``, and ``Rainfall(mm)``.

    Raises:
        FileNotFoundError: If ``input_path`` does not exist.
    """
    input_path = Path(input_path)
    output_dir = Path(output_dir)

    logger.info("Starting clean_rainfall pipeline for '%s'.", input_path)

    df = load_raw(input_path)
    df = clean_text_columns(df)
    df = parse_dates(df, col="Date")
    df = normalize_numeric(df, col="Rainfall(mm)")
    df = deduplicate(df, subset=["Date_parsed", "Region"])

    # Select, rename, and sort final columns
    clean = df.loc[:, ["Date_parsed", "Region", "Rainfall(mm)_norm"]].rename(
        columns={"Date_parsed": "Date", "Rainfall(mm)_norm": "Rainfall(mm)"}
    )
    clean = clean.sort_values(["Date", "Region"]).reset_index(drop=True)

    save_cleaned(clean, output_dir / "cleaned_rainfall.csv")
    save_summary(clean, output_dir / "summary.txt")

    logger.info("clean_rainfall pipeline complete. %d row(s) in output.", len(clean))
    return clean
