# UV Migration Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Migrate this FastAPI project from an ad hoc Conda-backed setup to a `uv`-managed project using dependencies sourced from `fastapi-env`.

**Architecture:** Keep the existing single-file app structure, define project metadata and direct dependencies in `pyproject.toml`, and let `uv` create and lock the environment. Add a small regression test suite so the current endpoints are verified after migration.

**Tech Stack:** Python 3.13, FastAPI, uv, pytest

---

### Task 1: Create the uv project manifest

**Files:**
- Create: `pyproject.toml`
- Modify: `requirements.txt`

**Step 1:** Add `pyproject.toml` with project metadata, Python version, direct dependencies migrated from `fastapi-env`, and a dev dependency group for `pytest`.

**Step 2:** Replace the placeholder `requirements.txt` with the same direct dependency set so the project still has a simple export file.

**Step 3:** Run `uv lock` to resolve and generate `uv.lock`.

### Task 2: Add regression coverage for the existing app

**Files:**
- Create: `tests/test_main.py`

**Step 1:** Add tests for `GET /` and `GET /hello/{name}` using FastAPI's `TestClient`.

**Step 2:** Run `uv run pytest tests/test_main.py -v` and verify both tests pass.

### Task 3: Verify the migrated environment

**Files:**
- No file changes

**Step 1:** Run `uv sync`.

**Step 2:** Run `uv run pytest`.

**Step 3:** Run `uv run python -c "from main import app; print(app.title)"`.

**Step 4:** Record any remaining environment caveats, especially that the workspace is not a Git repository.
