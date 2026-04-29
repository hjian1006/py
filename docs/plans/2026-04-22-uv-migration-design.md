# UV Migration Design

**Context**

This project is currently a minimal FastAPI app with `main.py`, a legacy `.venv`, and a placeholder `requirements.txt`. The desired source of truth for dependencies is the Conda environment `fastapi-env` at `/opt/miniconda3/envs/fastapi-env`.

**Decision**

Use a minimal migration to `uv`:
- keep the existing app layout
- add a `pyproject.toml` for `uv`
- migrate the project-relevant packages from `fastapi-env` into direct dependencies
- let `uv` resolve and lock transitive dependencies

**Why This Approach**

Migrating the full Conda environment snapshot would pull in many transitive and Conda-managed packages that do not belong in a maintainable app manifest. Using the top-level app dependencies from `fastapi-env` preserves the intended tooling and libraries while letting `uv` manage resolution cleanly.

**Artifacts**

- `pyproject.toml`: new `uv` project definition
- `requirements.txt`: sanitized dependency snapshot aligned with the new `uv` manifest
- `tests/test_main.py`: regression tests for the current FastAPI endpoints
- `uv.lock`: generated lockfile after resolution

**Validation**

- `uv sync`
- `uv run pytest`
- `uv run python -c "from main import app; print(app.title)"`

**Notes**

This workspace is not a Git repository, so the normal commit step from the planning workflow is not applicable here.
