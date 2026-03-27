"""Tests for rainfall_cleaner.io module."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from rainfall_cleaner.io import load_raw, save_cleaned, save_summary


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def sample_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Date": pd.to_datetime(["2024-01-01", "2024-01-05"]),
            "Region": ["North", "North"],
            "Rainfall(mm)": [12.5, 20.3],
        }
    )


@pytest.fixture()
def sample_csv(tmp_path: Path, sample_df: pd.DataFrame) -> Path:
    """Write sample_df to a temp CSV and return the path."""
    csv_path = tmp_path / "messy_rainfall.csv"
    sample_df.to_csv(csv_path, index=False)
    return csv_path


# ---------------------------------------------------------------------------
# load_raw
# ---------------------------------------------------------------------------


def test_load_raw_returns_dataframe(sample_csv: Path) -> None:
    df = load_raw(sample_csv)
    assert isinstance(df, pd.DataFrame)


def test_load_raw_correct_shape(sample_csv: Path) -> None:
    df = load_raw(sample_csv)
    assert df.shape == (2, 3)


def test_load_raw_columns(sample_csv: Path) -> None:
    df = load_raw(sample_csv)
    assert set(df.columns) == {"Date", "Region", "Rainfall(mm)"}


def test_load_raw_file_not_found(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        load_raw(tmp_path / "nonexistent.csv")


def test_load_raw_accepts_path_object(sample_csv: Path) -> None:
    df = load_raw(Path(sample_csv))
    assert len(df) == 2


# ---------------------------------------------------------------------------
# save_cleaned
# ---------------------------------------------------------------------------


def test_save_cleaned_creates_file(tmp_path: Path, sample_df: pd.DataFrame) -> None:
    out = tmp_path / "output" / "cleaned.csv"
    save_cleaned(sample_df, out)
    assert out.exists()


def test_save_cleaned_content_round_trips(tmp_path: Path, sample_df: pd.DataFrame) -> None:
    out = tmp_path / "cleaned.csv"
    save_cleaned(sample_df, out)
    loaded = pd.read_csv(out)
    assert len(loaded) == len(sample_df)
    assert list(loaded.columns) == list(sample_df.columns)


def test_save_cleaned_creates_parent_dirs(tmp_path: Path, sample_df: pd.DataFrame) -> None:
    deep_path = tmp_path / "a" / "b" / "c" / "cleaned.csv"
    save_cleaned(sample_df, deep_path)
    assert deep_path.exists()


# ---------------------------------------------------------------------------
# save_summary
# ---------------------------------------------------------------------------


def test_save_summary_creates_file(tmp_path: Path, sample_df: pd.DataFrame) -> None:
    out = tmp_path / "summary.txt"
    save_summary(sample_df, out)
    assert out.exists()


def test_save_summary_non_empty(tmp_path: Path, sample_df: pd.DataFrame) -> None:
    out = tmp_path / "summary.txt"
    save_summary(sample_df, out)
    content = out.read_text(encoding="utf-8")
    assert len(content) > 0


def test_save_summary_contains_stats(tmp_path: Path, sample_df: pd.DataFrame) -> None:
    out = tmp_path / "summary.txt"
    save_summary(sample_df, out)
    content = out.read_text(encoding="utf-8")
    # describe() always emits 'count'
    assert "count" in content


def test_save_summary_creates_parent_dirs(tmp_path: Path, sample_df: pd.DataFrame) -> None:
    deep_path = tmp_path / "nested" / "dir" / "summary.txt"
    save_summary(sample_df, deep_path)
    assert deep_path.exists()


# ---------------------------------------------------------------------------
# Integration: clean_rainfall pipeline
# ---------------------------------------------------------------------------


def test_clean_rainfall_integration(tmp_path: Path) -> None:
    """Full pipeline on a small hand-crafted messy CSV."""
    from rainfall_cleaner import clean_rainfall

    # Build a small messy CSV similar to the source dataset
    messy = pd.DataFrame(
        {
            "Date": [
                "2024-01-01",
                "2024-01-02",
                "junk_row",
                "",
                "2024-01-05",
                "2024-01-05",
            ],
            "Rainfall(mm)": [
                " 12.5 ",
                None,
                "junk_value",
                None,
                "20,3",
                "20,3",
            ],
            "Region": ["  north  ", "SOUTH", "??", "East", "north", "north"],
            "Note": ["ok", "ok", "bad", "missing", "ok", "dup"],
        }
    )
    input_csv = tmp_path / "messy.csv"
    messy.to_csv(input_csv, index=False)

    result = clean_rainfall(input_path=input_csv, output_dir=tmp_path / "out")

    # Pipeline should return a DataFrame
    assert isinstance(result, pd.DataFrame)
    # No NaN values in output
    assert result.isna().sum().sum() == 0
    # Only the three expected columns
    assert set(result.columns) == {"Date", "Region", "Rainfall(mm)"}
    # Rows 0 (North/2024-01-01), 1 (South/2024-01-02), and 4 (North/2024-01-05) survive
    # date parsing. Row 5 is a duplicate of row 4 and is dropped. Rows 2 and 3 have
    # unparseable dates and are removed → 3 rows total.
    assert len(result) == 3
    # Output files exist
    assert (tmp_path / "out" / "cleaned_rainfall.csv").exists()
    assert (tmp_path / "out" / "summary.txt").exists()
