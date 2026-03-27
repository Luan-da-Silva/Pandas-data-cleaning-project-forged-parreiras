# rainfall-cleaner

A production-ready Python package for cleaning messy rainfall CSV data.

Transforms raw, inconsistent CSV files — with mixed date formats, comma decimals,
duplicate rows, and stray junk values — into tidy, analysis-ready datasets.

---

## Installation

```bash
pip install -e .
```

For development (includes pytest):

```bash
pip install -e ".[dev]"
```

Requires Python ≥ 3.9.

---

## Usage

### Full pipeline (recommended)

```python
from pathlib import Path
from rainfall_cleaner import clean_rainfall

cleaned = clean_rainfall(
    input_path=Path("data/messy_rainfall.csv"),
    output_dir=Path("results"),
)
print(cleaned.head())
```

This runs the complete load → clean → save pipeline and returns the cleaned
`DataFrame`. Two files are written to `output_dir`:

| File | Contents |
|------|----------|
| `cleaned_rainfall.csv` | Tidy 3-column CSV (`Date`, `Region`, `Rainfall(mm)`) |
| `summary.txt` | Descriptive statistics (`df.describe(include='all')`) |

### Step-by-step API

```python
from pathlib import Path
import pandas as pd
from rainfall_cleaner.io import load_raw, save_cleaned, save_summary
from rainfall_cleaner.cleaning import (
    clean_text_columns,
    parse_dates,
    normalize_numeric,
    deduplicate,
)
from rainfall_cleaner.plotting import plot_rainfall

df = load_raw(Path("data/messy_rainfall.csv"))
df = clean_text_columns(df)                          # strip whitespace, title-case Region
df = parse_dates(df, col="Date")                     # coerce bad dates → drop rows
df = normalize_numeric(df, col="Rainfall(mm)")       # comma→dot, median imputation
df = deduplicate(df, subset=["Date_parsed", "Region"])

clean = df[["Date_parsed", "Region", "Rainfall(mm)_norm"]].rename(
    columns={"Date_parsed": "Date", "Rainfall(mm)_norm": "Rainfall(mm)"}
).sort_values(["Date", "Region"]).reset_index(drop=True)

save_cleaned(clean, Path("results/cleaned_rainfall.csv"))
save_summary(clean, Path("results/summary.txt"))
fig = plot_rainfall(clean, output_path=Path("results/quick_plot.png"))
```

---

## API Reference

### `rainfall_cleaner` (top-level)

#### `clean_rainfall(input_path, output_dir) -> DataFrame`
Full pipeline: load → clean → save. Returns the cleaned DataFrame.

---

### `rainfall_cleaner.cleaning`

#### `clean_text_columns(df) -> DataFrame`
Strip leading/trailing whitespace from all `object` columns and apply
`.str.title()` to the `Region` column.

#### `parse_dates(df, col) -> DataFrame`
Parse `col` with `pd.to_datetime(errors='coerce')`, store result in
`Date_parsed`, and drop rows where parsing produced `NaT`.

#### `normalize_numeric(df, col) -> DataFrame`
Replace comma decimal separators with dots, strip spaces, convert to `float`,
and fill `NaN` with the column median. Result stored in `<col>_norm`.

#### `deduplicate(df, subset) -> DataFrame`
Drop duplicate rows on the given `subset` of columns; keep first occurrence.

---

### `rainfall_cleaner.io`

#### `load_raw(path) -> DataFrame`
Read a raw CSV file. Raises `FileNotFoundError` if the file does not exist.

#### `save_cleaned(df, path) -> None`
Write a DataFrame to CSV (no index). Creates parent directories as needed.

#### `save_summary(df, path) -> None`
Write `df.describe(include='all')` as plain text. Creates parent directories as needed.

---

### `rainfall_cleaner.plotting`

#### `plot_rainfall(df, ...) -> Figure`
Render a per-region rainfall time-series line chart. Optionally save to disk.

**Parameters:**
- `date_col` – name of the datetime column (default: `"Date"`)
- `rainfall_col` – name of the rainfall column (default: `"Rainfall(mm)"`)
- `region_col` – name of the region column (default: `"Region"`)
- `output_path` – if given, saves the figure to this path
- `dpi` – resolution in dots per inch (default: `160`)

---

## Running Tests

```bash
pytest tests/ -v
```

---

## Project Structure

```
rainfall_cleaner/
    __init__.py     # Public API: clean_rainfall + re-exports
    cleaning.py     # Text, date, numeric, and dedup functions
    io.py           # load_raw, save_cleaned, save_summary
    plotting.py     # plot_rainfall
tests/
    test_cleaning.py
    test_io.py
pyproject.toml
README.md
```

---

## License

MIT
