<!--
Author:    Miko Meller
Version:   0.1.3
Purpose:   Project overview, quick start (offline mock, Nemotron via Nebius, Flower AgentApp), architecture
Filename:  README.md
Pathname:  cardiovascular_flower/README.md
-->

# CardioFlow Agent 🫀🌸

**Agentic, physics-validated aortic hemodynamics.** You give it a patient case and a natural-language request
("calculate pressure gradient and wall shear stress"). **NVIDIA Nemotron 3 Super (120B-A12B)** then plans the workflow,
calls physics tools, monitors the solver, recovers from a diverged run, enforces physics validation, reads a
CFD figure (if a vision model is available) and writes a report with a confidence summary.

> **Research use only.** Not a medical device and not for clinical decisions.

## Quick start (≈ 1 minute, no GPU, no OpenFOAM)
```bash
uv sync                                                  # creates .venv from uv.lock (Python >= 3.11)
uv run cardioflow --backend mock                         # offline: full tool loop, no LLM tokens
```

### With Nemotron 3 Super (Nebius Token Factory, OpenAI-compatible)
```bash
export NEBIUS_API_KEY=...                                # never commit keys (.env is git-ignored)
uv run cardioflow --backend nebius --list-models         # numbered list of all models visible to your key
uv run cardioflow --backend nebius --case 0014_H_AO_COA   # lists models, then asks: number or id (Enter = default)
uv run cardioflow --backend nebius --case BPM120 "Is this coarctation above the 20 mmHg threshold?"
```
After listing all models, the CLI asks for the **model** used for planning, tool use and the summary (Enter =
`nvidia/nemotron-3-super-120b-a12b`). If that model is text-only, it also asks for a **vision model** to read CFD
figures (`0` = skip). `--model <id>` or `NEMOTRON_MODEL` / `NEMOTRON_VL_MODEL` skip the prompts (non-interactive runs use the defaults).
`NEBIUS_BASE_URL` overrides the endpoint (default `https://api.tokenfactory.nebius.com/v1`).

### As a Flower AgentApp (experimental, needs Flower Agent / SuperGrid access)
```bash
uv run flwr build                                        # builds the .fab (code, prompts, configs)
uv run flwr login supergrid
uv run flwr run . supergrid --stream                           # config: [tool.flwr.app.config.agent] in pyproject.toml
```

Tests: `uv sync --extra dev && uv run pytest -q`. The Flower bundle only carries text files, so STL/CSV case data is
fetched from the public AortaCFD repo at runtime (`flower_agent/agent_app.py`).

Each run writes `runs/<timestamp>_<case>/` with `report.md`, the plots and the solver logs.

## What happens in a run
```mermaid
flowchart LR
  U["NL request + case"] --> A["Agent loop<br/>Nemotron 3 Super 120B-A12B"]
  A -->|tool| G["geometry_metrics<br/>STL slicing → throat, stenosis %"]
  A -->|tool| W["run_wave1d<br/>1D pulse-wave solver"]
  W --> M["check_log<br/>diverged? → reduce CFL, re-run"]
  A -->|tool| R["run_rom<br/>Young-Tsai ΔP, Bernoulli, WSS, virtual repair"]
  A -->|tool| V["validate<br/>mass conservation, ranges, consistency, 3D benchmark"]
  A -->|vision| I["interpret_image<br/>reference CFD figure"]
  V --> P["report.md + plots + confidence"]
```

| Hackathon success criterion | Where it is covered |
|---|---|
| 1. Case + natural-language request | `uv run cardioflow "<request>" --case ...` |
| 2. Agent builds a simulation plan | Nemotron JSON action loop (`src/cardioflow/agent.py`) |
| 3. Real geometry tool | STL slicing of the real VMR/AortaCFD geometry (`tools/geometry.py`) |
| 4. Prepare and launch a solver | 1D pulse-wave solver (`solvers/wave1d.py`). OpenFOAM/AortaCFD adapter is on the roadmap |
| 5. Monitor solver execution | `tools/monitor.py`, real divergence at CFL 1.6, recovery at 0.8 |
| 6. Pressure, velocity, WSS | `solvers/rom.py` |
| 7. Physics validation check | `validation.py`: mass conservation, ranges, model consistency, 3D benchmark |
| 8. Scientific report + plots | `report.py` → `runs/.../report.md` |

## Repository layout
```
src/cardioflow/      agent, llm backends, case loader, tools/, solvers/, validation, report
flower_agent/        Flower AgentApp wrapper
prompts/             system prompt, tool contract, summary/vision prompts, hackathon scope (edit without code changes)
cases/               public reference cases (AortaCFD / SimVascular VMR, MIT), see cases/ATTRIBUTION.md
tests/               smoke tests (pytest)
doc/                 tasks/todo.md, architecture/, submission.md
market_research/     market needs analysis
project_description/ hackathon proposal and data checklist
```

## Data and credits
Case geometries, flow waveforms, the benchmark values and the reference figures come from
[AortaCFD-app](https://github.com/JieWangnk/AortaCFD-app) (MIT, © 2025 Jie Wang, University of Manchester).
They are derived from the SimVascular Vascular Model Repository. See `cases/ATTRIBUTION.md`.
