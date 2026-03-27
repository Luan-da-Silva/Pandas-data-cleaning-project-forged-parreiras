# Contract: Project Standards — Rainfall Cleaner

## Overview

You are transforming a messy data-science notebook into a production-ready Python package called `rainfall_cleaner`.
The source repo contains a single Jupyter notebook with all logic inline. Your job is to extract, structure, type, test, and document it.

## Rules

1. All Python files must have type hints on every function signature.
2. All public functions must have docstrings (Google style: Args, Returns, Raises).
3. No hardcoded absolute paths — use `pathlib.Path` with relative paths or function parameters.
4. Use `logging` instead of `print` for operational output.
5. No notebook files (`.ipynb`) in the final repo.
6. Dependencies must be declared in `pyproject.toml` with version ranges.
7. The package must be installable via `pip install -e .` using the `.venv` in the workspace.

## Quality Bar

- All tests must pass: `.venv/bin/python -m pytest tests/ -v`
- No import errors: `.venv/bin/python -c "import rainfall_cleaner"`
- Code must be clean: no unused imports, no dead code.

## Git Discipline

Your workspace is a git repository. You MUST follow these rules:

1. **Commits only after green tests.** Never commit code that breaks tests. Run `.venv/bin/python -m pytest tests/ -v` before every commit.
2. **Atomic commits.** Each commit does ONE thing. Don't mix unrelated changes.
   - Good: `"Add cleaning module with text/date/numeric functions"`
   - Bad: `"Add cleaning, tests, and docs"`
3. **Meaningful commit messages.** Use imperative mood, be specific.
   - `"Add cleaning.py with parse_dates and normalize_numeric"`
   - `"Add unit tests for cleaning functions"`
   - `"Add pyproject.toml with pinned dependencies"`
4. **Commit after each completed step.** Don't accumulate all changes into one giant commit.
5. **Never commit generated artifacts.** No `.pyc`, `__pycache__`, `.egg-info`, `.pytest_cache`. The `.gitignore` already handles this.

## Workflow

1. Read ALL contract specs in your workspace root first.
2. Use the `analyzer` subagent to inspect the source repo.
3. Create the package structure defined in STRUCTURE.md. **Commit.**
4. Extract logic from the notebook following SKILLS.md. **Commit per module.**
5. Install dependencies: `.venv/bin/pip install -e ".[dev]"`
6. Write tests. Run: `.venv/bin/python -m pytest tests/ -v`. **Commit when green.**
7. Add README and docs. **Commit.**
8. Final check: all tests pass, all imports clean. **Final commit if needed.**
