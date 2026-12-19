# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project state

Early-stage scaffold. The only code is `main.py`, a placeholder `main()` that prints a greeting. FastAPI and uvicorn are declared as dependencies but no app is wired up yet. There are no tests, linter or formatter configured, and `README.md` is empty.

## Tooling

- Python 3.12 (pinned in `.python-version`), managed with **uv**. `uv.lock` is committed. Use uv commands rather than pip.
- Dependencies are pinned to minor ranges in `pyproject.toml` (`fastapi>=0.115,<0.116`, `uvicorn>=0.32,<0.33`). Keep those bounds in mind when adding code that relies on newer APIs.

## Commands

```sh
uv sync                      # create .venv and install locked dependencies
uv run python main.py        # run the current entry point
uv add <package>             # add a dependency (updates pyproject.toml and uv.lock)
```

Once a FastAPI `app` object exists (e.g. `app = FastAPI()` in `main.py`), run it with:

```sh
uv run uvicorn main:app --reload
```
