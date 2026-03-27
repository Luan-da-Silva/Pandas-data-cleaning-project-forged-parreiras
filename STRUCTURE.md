# Contract: Repository Structure — Rainfall Cleaner

The output repository must follow this exact layout:

```
rainfall_cleaner/
    __init__.py            # Public API: from rainfall_cleaner import clean_rainfall
    cleaning.py            # Core cleaning pipeline (text, dates, numerics, dedup)
    io.py                  # Load raw CSV, save cleaned CSV, save summary
    plotting.py            # Visualization functions (rainfall line plot)
tests/
    __init__.py
    test_cleaning.py       # Tests for each cleaning step
    test_io.py             # Tests for load/save functions
pyproject.toml             # Package metadata + dependencies + [dev] extras
README.md                  # Description, installation, usage examples
.gitignore                 # Python defaults
```

## Rules

- No Jupyter notebooks in the final repo.
- No `data/` or `results/` directories — those are runtime artifacts, not package code.
- No loose scripts in the root. All code lives in `rainfall_cleaner/` or `tests/`.
- `__init__.py` must expose the main public function: `clean_rainfall`.
- `pyproject.toml` must define `[project.optional-dependencies] dev = ["pytest"]`.
