<!--
Author:    Miko Meller
Version:   0.1.2
Purpose:   Lessons learned (corrections and the rules that prevent repeats) for the CardioFlow project
Filename:  lessons.md
Pathname:  cardiovascular_flower/doc/tasks/lessons.md
-->

# Lessons Learned

Earlier lessons from the market-research phase are in `market_research/lessons.md`.

## 2026-12-02: Used pip instead of uv
- **What went wrong:** the setup instructions used `python -m venv` + `pip install -e .`. The owner works with **uv**.
- **Hidden bug it exposed:** `uv sync` resolves for every Python version allowed by `requires-python`. `>=3.10` conflicted
  with `flwr` (needs >= 3.11). pip had hidden this.
- **Rule:** use `uv sync` / `uv run` / `uv.lock` for all Python setup and run instructions, never pip. Verify
  with `uv sync` (not pip) before handing over, and keep `requires-python` consistent with every dependency.

## 2026-12-02: No Python pin, so uv picked a 3.15 pre-release
- **What went wrong:** `uv sync` on the Mac created `.venv` with CPython 3.15 (beta). The editable install
  (`_editable_impl_cardioflow.pth` → `src/`) was not picked up, giving `ModuleNotFoundError: No module named 'cardioflow'`.
- **Fix:** `.python-version` = 3.12 (stable, supported by flwr and all dependencies). Run `uv sync` and uv rebuilds `.venv`.
- **Rule:** always commit a `.python-version` pin with a stable Python next to `pyproject.toml`/`uv.lock`.

## 2026-12-02: Hard-coded the model instead of letting the user choose
- **What went wrong:** asked for a specific model, I made it the fixed default. The owner wants to **pick the model
  at runtime from the listed models**.
- **Rule:** user-selectable settings (model ids, endpoints) are inputs. List the options, prompt for the choice
  (number or id, Enter = default), and keep `--flag`/env overrides for non-interactive runs.
