"""Tests for rainfall_cleaner.cleaning module."""

from __future__ import annotations

import pandas as pd
import pytest

from rainfall_cleaner.cleaning import (
    clean_text_columns,
    deduplicate,
    normalize_numeric,
    parse_dates,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def messy_df() -> pd.DataFrame:
    """Small DataFrame that mirrors the kinds of defects in the source dataset."""
    return pd.DataFrame(
        {
            "Date": [
                "2024-01-01",
                "  2024-01-02  ",
                "junk_row",
                "",
                "2024-01-05",
                "2024-01-05",
            ],
            "Rainfall(mm)": [" 12.5 ", None, "junk_value", None, "20,3", "20,3"],
            "Region": ["  north  ", "SOUTH", "??", "East", "north", "north"],
            "Note": ["ok", "ok", "bad", "missing", "ok", "dup"],
        }
    )


# ---------------------------------------------------------------------------
# clean_text_columns
# ---------------------------------------------------------------------------


def test_clean_text_columns_strips_whitespace() -> None:
    df = pd.DataFrame({"Date": ["  2024-01-01  "], "Region": [" north "]})
    result = clean_text_columns(df)
    assert result["Date"].iloc[0] == "2024-01-01"
    assert result["Region"].iloc[0] == "North"


def test_clean_text_columns_title_case_region() -> None:
    df = pd.DataFrame({"Region": ["NORTH", "south", "eAsT"]})
    result = clean_text_columns(df)
    assert list(result["Region"]) == ["North", "South", "East"]


def test_clean_text_columns_does_not_mutate_input() -> None:
    df = pd.DataFrame({"Region": ["  NORTH  "]})
    original_value = df["Region"].iloc[0]
    clean_text_columns(df)
    assert df["Region"].iloc[0] == original_value


def test_clean_text_columns_no_region_column() -> None:
    """Should not raise even when 'Region' is absent."""
    df = pd.DataFrame({"Value": ["  hello  "]})
    result = clean_text_columns(df)
    assert result["Value"].iloc[0] == "hello"


# ---------------------------------------------------------------------------
# parse_dates
# ---------------------------------------------------------------------------


def test_parse_dates_valid_rows_kept() -> None:
    df = pd.DataFrame({"Date": ["2024-01-01", "2024-01-05"]})
    result = parse_dates(df, "Date")
    assert len(result) == 2
    assert "Date_parsed" in result.columns


def test_parse_dates_invalid_dropped() -> None:
    df = pd.DataFrame({"Date": ["2024-01-01", "junk_row", "", "not-a-date"]})
    result = parse_dates(df, "Date")
    # Only the valid ISO date should survive
    assert len(result) == 1
    assert result["Date_parsed"].iloc[0] == pd.Timestamp("2024-01-01")


def test_parse_dates_result_is_datetime() -> None:
    df = pd.DataFrame({"Date": ["2024-06-15"]})
    result = parse_dates(df, "Date")
    assert pd.api.types.is_datetime64_any_dtype(result["Date_parsed"])


def test_parse_dates_missing_column_raises() -> None:
    df = pd.DataFrame({"Other": ["2024-01-01"]})
    with pytest.raises(KeyError, match="'Date' not found"):
        parse_dates(df, "Date")


def test_parse_dates_does_not_mutate_input() -> None:
    df = pd.DataFrame({"Date": ["2024-01-01", "bad"]})
    original_len = len(df)
    parse_dates(df, "Date")
    assert len(df) == original_len


# ---------------------------------------------------------------------------
# normalize_numeric
# ---------------------------------------------------------------------------


def test_normalize_numeric_comma_to_dot() -> None:
    df = pd.DataFrame({"Rainfall(mm)": ["20,3"]})
    result = normalize_numeric(df, "Rainfall(mm)")
    assert result["Rainfall(mm)_norm"].iloc[0] == pytest.approx(20.3)


def test_normalize_numeric_strips_spaces() -> None:
    df = pd.DataFrame({"Rainfall(mm)": [" 12.5 "]})
    result = normalize_numeric(df, "Rainfall(mm)")
    assert result["Rainfall(mm)_norm"].iloc[0] == pytest.approx(12.5)


def test_normalize_numeric_nan_imputed_with_median() -> None:
    # Median of [10.0, 20.0] = 15.0; NaN should become 15.0
    df = pd.DataFrame({"Rainfall(mm)": ["10.0", None, "20.0"]})
    result = normalize_numeric(df, "Rainfall(mm)")
    assert result["Rainfall(mm)_norm"].iloc[1] == pytest.approx(15.0)


def test_normalize_numeric_no_nan_remaining() -> None:
    df = pd.DataFrame({"Rainfall(mm)": ["10", "bad_value", "30"]})
    result = normalize_numeric(df, "Rainfall(mm)")
    assert result["Rainfall(mm)_norm"].isna().sum() == 0


def test_normalize_numeric_missing_column_raises() -> None:
    df = pd.DataFrame({"Other": ["10"]})
    with pytest.raises(KeyError, match="'Rainfall\\(mm\\)' not found"):
        normalize_numeric(df, "Rainfall(mm)")


# ---------------------------------------------------------------------------
# deduplicate
# ---------------------------------------------------------------------------


def test_deduplicate_removes_exact_duplicates() -> None:
    df = pd.DataFrame(
        {
            "Date_parsed": pd.to_datetime(["2024-01-05", "2024-01-05"]),
            "Region": ["North", "North"],
            "Value": [20.3, 20.3],
        }
    )
    result = deduplicate(df, subset=["Date_parsed", "Region"])
    assert len(result) == 1


def test_deduplicate_keeps_first_occurrence() -> None:
    df = pd.DataFrame(
        {
            "Date_parsed": pd.to_datetime(["2024-01-05", "2024-01-05"]),
            "Region": ["North", "North"],
            "Value": [1.0, 2.0],
        }
    )
    result = deduplicate(df, subset=["Date_parsed", "Region"])
    assert result["Value"].iloc[0] == 1.0


def test_deduplicate_unique_rows_unchanged() -> None:
    df = pd.DataFrame(
        {
            "Date_parsed": pd.to_datetime(["2024-01-01", "2024-01-02"]),
            "Region": ["North", "South"],
        }
    )
    result = deduplicate(df, subset=["Date_parsed", "Region"])
    assert len(result) == 2


def test_deduplicate_missing_column_raises() -> None:
    df = pd.DataFrame({"A": [1, 2]})
    with pytest.raises(KeyError):
        deduplicate(df, subset=["NonExistent"])


def test_deduplicate_resets_index() -> None:
    df = pd.DataFrame(
        {
            "Date_parsed": pd.to_datetime(["2024-01-05", "2024-01-05"]),
            "Region": ["North", "North"],
        },
        index=[5, 10],
    )
    result = deduplicate(df, subset=["Date_parsed", "Region"])
    assert list(result.index) == [0]
