<!--
Author:    Miko Meller
Version:   0.1.2
Purpose:   Hackathon scope and context for the incoming system prompt: goal, success criteria, tools, data,
           constraints. Paste or reference this file when the final system prompt arrives.
Filename:  hackathon_scope.md
Pathname:  cardiovascular_flower/prompts/hackathon_scope.md
-->

# Hackathon scope: CardioFlow Agent (Flower Hackathon, 2 Dec 2026)

## Goal
Turn patient-specific aortic CFD from a manual pipeline into an autonomous, physics-aware agent workflow.
The agent plans, executes, monitors, validates and explains, and physics solvers stay the source of truth.

## Model and runtime
- LLM: **NVIDIA Nemotron 3 Super 120B-A12B** (`nvidia/nemotron-3-super-120b-a12b`) via Nebius Token Factory
  (OpenAI-compatible): planning, tool calls, diagnosing failures, scientific summary. Optional vision model
  (Nemotron VL) for reading CFD figures.
- Runtime: local CLI (`uv run cardioflow`) and a **Flower AgentApp** (`flower_agent/agent_app.py`).

## Success criteria (from the proposal, §11)
1. Case + natural-language request
2. Valid simulation plan
3. At least one real geometry/meshing tool
4. Prepare and launch a solver case
5. Monitor execution and convergence
6. Pressure, velocity, WSS
7. At least one explicit physics validation check
8. Concise scientific report with results and plots

## Tools (contract in `prompts/tools.json`)
list_cases · inspect_case · geometry_metrics · run_wave1d · check_log · run_rom · validate · interpret_image · write_report

## Data
`cases/0014_H_AO_COA` (VMR pediatric coarctation) and `cases/BPM120` (pediatric CoA with a 3D CFD benchmark).
Both come from AortaCFD-app (MIT), see `cases/ATTRIBUTION.md`.

## Constraints
- Research use only. Never present results as diagnosis. Cite only numbers returned by tools.
- No OpenFOAM installation today (data-lock rule). Use the reduced-order and 1D solvers, plus the AortaCFD reference values.
- Never put API keys in code or the repo (`NEBIUS_API_KEY` comes from the environment).
- A result is reported only after the validation gate, and the report states confidence and limitations.

## Where to put the final system prompt
Replace the body of `prompts/system_prompt.md`. Keep the JSON reply protocol and the tool list, because the
agent loop parses them. `CARDIOFLOW_PROMPT_DIR` can point to another prompt folder.
