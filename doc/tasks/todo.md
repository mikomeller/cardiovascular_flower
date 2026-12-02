<!--
Author:    Miko Meller
Version:   0.1.5
Purpose:   Plan and progress tracker for CardioFlow Agent (hackathon build + long-term roadmap)
Filename:  todo.md
Pathname:  cardiovascular_flower/doc/tasks/todo.md
-->

# CardioFlow Agent: Plan and Status (2 Dec 2026)

## Hackathon build (submission 15:00 CET)
- [x] Scaffold package, bundle public AortaCFD/VMR cases with attribution
- [x] Geometry tool: STL slicing → throat area, stenosis %, length
- [x] Reduced-order solver: Young-Tsai ΔP, modified Bernoulli, Poiseuille WSS, Re, Womersley, virtual repair
- [x] 1D pulse-wave solver with log, real divergence at CFL 1.6, recovery at 0.8, mass conservation
- [x] Monitor, validation gate, report with plots
- [x] LLM backends: Nebius (default `nvidia/nemotron-3-super-120b-a12b`; optional VL model for figures), Flower runtime, offline mock
- [x] Flower AgentApp wrapper
- [x] Prompts externalised in `prompts/` (system, tools.json, summary, vision, hackathon_scope), ready for the final system prompt
- [ ] Insert the final hackathon system prompt into `prompts/system_prompt.md` (keep the JSON protocol and tool list)
- [x] Switched to **uv** (`uv sync`, `uv run`, `uv.lock`); requires-python >= 3.11 (needed by flwr); `uv run flwr build` succeeds (LICENSE + flwr dependency added; STL/CSV fetched at runtime because the bundle holds text files only)
- [x] Automatic solver monitoring: every `run_wave1d` checks its own log (`monitor` in the result + `check_log (auto monitor)` in the trace), so criterion 5 holds even if the model skips `check_log`
- [x] `OpenCardioFlow.pdf` moved to `project_description/`
- [x] Tests: 4 smoke tests pass. Nebius HTTP path tested against a local OpenAI-compatible stub
- [x] **Live run with NEBIUS_API_KEY** (owner): report kept in `runs/20261202-150508_0014_H_AO_COA/` (Nemotron 3 Super + Nemotron 3.5 Super VL)
- [x] Repo is public
- [x] Demo video (2:08, 1080p, no audio) built from the live run: `hackatons/1_20261202_hack_accel/cardioflow_demo.mp4` (rebuild: `uv run python hackatons/1_20261202_hack_accel/make_video.py`)
- [ ] Submit the form (owner), see `doc/submission.md`

## Next (after the hackathon)
- [ ] AortaCFD/OpenFOAM 12 adapter (Docker), with the agent choosing ROM vs 3D by accuracy and time budget
- [ ] Surrogate (PhysicsNeMo MeshGraphNet/FNO) trained on AortaCFD + SynthAorta (SynthAorta is GPL code, so keep it separate)
- [ ] Flower federated surrogate training across hospitals
- [ ] Wearable inputs (HR, cuffless BP, PWV) → boundary conditions (see market_research)
- [ ] Credibility evidence pack (ASME V&V 40) for pharma and medtech buyers

## Results
- Mock run on 0014_H_AO_COA: throat 8.6 mm (22.6 % diameter stenosis), peak ΔP 4.1 mmHg (modified Bernoulli 7.6), confidence HIGH with 1 warning (Re ≈ 3900).
- BPM120: the ROM overestimates the mean ΔP against 3D CFD (23.8 vs 11.3 mmHg), and the validation flags it as a WARN → recommends 3D CFD. This shows the validation layer working as intended.
