# Contract: Transformation Skills — Rainfall Cleaner

Apply these transformations when converting the source notebook into the package.

## 1. Extract notebook logic into functions

The source notebook has 7 steps inline. Extract each into a named, testable function:

| Notebook step | Target function | Module |
|---------------|----------------|--------|
| Generate messy data | (skip — test fixture only) | — |
| Load & diagnose | `load_raw(path) -> DataFrame` | `io.py` |
| Clean text columns | `clean_text_columns(df) -> DataFrame` | `cleaning.py` |
| Parse dates safely | `parse_dates(df, col) -> DataFrame` | `cleaning.py` |
| Normalize numerics | `normalize_numeric(df, col) -> DataFrame` | `cleaning.py` |
| Deduplicate & tidy | `deduplicate(df, subset) -> DataFrame` | `cleaning.py` |
| Save outputs | `save_cleaned(df, path)`, `save_summary(df, path)` | `io.py` |

Create a pipeline function that chains them:
```python
def clean_rainfall(input_path: Path, output_dir: Path) -> DataFrame:
    """Full pipeline: load -> clean -> save. Returns the cleaned DataFrame."""
```

## 2. Add type hints

- All function signatures must have type annotations.
- Use `from __future__ import annotations` at the top of every module.
- Use `pathlib.Path` for file paths, `pd.DataFrame` for dataframes.

## 3. Add tests

Write pytest tests for each public function in `cleaning.py` and `io.py`:

- `test_clean_text_columns`: verify whitespace stripped, casing standardized.
- `test_parse_dates`: verify invalid dates become NaT and are dropped.
- `test_normalize_numeric`: verify comma->dot conversion, NaN imputation with median.
- `test_deduplicate`: verify duplicate rows removed.
- `test_load_raw`: verify CSV loaded correctly.
- `test_save_cleaned`: verify CSV written to disk.
- `test_clean_rainfall`: integration test — full pipeline on sample data.

Use `tmp_path` fixture for file I/O tests. Create small inline DataFrames as fixtures.

## 4. Add documentation

- Module-level docstrings explaining purpose.
- Function docstrings with Args/Returns (Google style).
- README.md with: project description, installation (`pip install -e .`), usage example, API reference.

## 5. Clean dependencies

In `pyproject.toml`:
```toml
[project]
name = "rainfall-cleaner"
version = "0.1.0"
requires-python = ">=3.9"
dependencies = [
    "pandas>=2.0,<3",
    "matplotlib>=3.5,<4",
]

[project.optional-dependencies]
dev = ["pytest>=7.0"]
```
