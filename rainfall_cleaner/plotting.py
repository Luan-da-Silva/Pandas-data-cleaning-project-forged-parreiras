"""Visualization functions for cleaned rainfall data.

Provides a single plotting helper that renders a per-region rainfall line
chart and optionally saves it to disk.
"""

from __future__ import annotations

import logging
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

logger = logging.getLogger(__name__)


def plot_rainfall(
    df: pd.DataFrame,
    date_col: str = "Date",
    rainfall_col: str = "Rainfall(mm)",
    region_col: str = "Region",
    output_path: Path | None = None,
    dpi: int = 160,
) -> plt.Figure:
    """Plot a per-region rainfall time series and optionally save to disk.

    Each unique region in ``region_col`` is drawn as a separate line on the
    same axes.  The figure is saved to ``output_path`` when provided.

    Args:
        df: Cleaned DataFrame containing date, rainfall, and region columns.
        date_col: Name of the datetime column to use as the x-axis.
        rainfall_col: Name of the numeric rainfall column to use as the y-axis.
        region_col: Name of the categorical column used to group lines.
        output_path: Optional file path where the figure will be saved.
            Parent directories are created automatically.
        dpi: Resolution (dots per inch) used when saving the figure.

    Returns:
        The :class:`matplotlib.figure.Figure` object.
    """
    fig, ax = plt.subplots()

    for region, group in df.groupby(region_col):
        group_sorted = group.sort_values(date_col)
        ax.plot(group_sorted[date_col], group_sorted[rainfall_col], marker="o", label=str(region))

    ax.set_xlabel("Date")
    ax.set_ylabel("Rainfall (mm)")
    ax.set_title("Rainfall over Time by Region")
    ax.legend()
    fig.tight_layout()

    if output_path is not None:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(output_path, dpi=dpi)
        logger.info("plot_rainfall: saved figure to '%s'.", output_path)

    return fig
