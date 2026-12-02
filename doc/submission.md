<!--
Author:    Miko Meller
Version:   0.1.2
Purpose:   Hackathon submission kit: form text, pitch, slide outline, demo-video script, final checklist
Filename:  submission.md
Pathname:  cardiovascular_flower/doc/submission.md
-->

# Submission kit: CardioFlow Agent

## Form text (copy and paste)
**Title:** CardioFlow Agent: agentic, physics-validated aortic hemodynamics

**One-liner:** You give it a patient's aorta and a plain-English request. Nemotron 3 Super plans,
runs, monitors, validates and explains the blood-flow analysis, with physics solvers as the source of truth.

**Problem:** Patient-specific cardiovascular CFD can give pressure gradients and wall shear stress without
catheterisation. In practice it takes experts hours to days per case and results vary between teams, so it
rarely reaches research cohorts, medtech evidence work or the clinic.

**What we built:**
- A Python agent in which **NVIDIA Nemotron 3 Super 120B-A12B** (via Nebius Token Factory) runs the whole workflow
  as tool calls:
  - real STL geometry analysis of a pediatric coarctation from the SimVascular / AortaCFD repositories,
  - a 1D pulse-wave solver with log monitoring (the agent sees a real divergence at CFL 1.6 and recovers by
    halving the time step),
  - reduced-order pressure drop, velocity and WSS, plus a "virtual repair" scenario,
  - a mandatory physics validation gate (mass conservation, ranges, cross-model consistency, benchmark
    against 3D CFD),
  - **vision** reading of a CFD result figure (when a Nemotron VL model is available), and an automatic report
    with a confidence level.
- The same agent ships as a **Flower AgentApp**, the path to federated training of fast surrogates across
  hospitals without moving patient data.

**Why it matters / who pays:** device makers and pharma need credible in-silico evidence and trial
endpoints now. Clinics follow once the tool is certified. See `market_research/market_needs.md`.

**Honest limits:** research use only. The reduced-order models are fast estimates, and the validation layer
flags when to escalate to 3D CFD (e.g. for BPM120 the ROM overestimates the mean ΔP against the 3D reference,
which the validation flags). OpenFOAM is not run live in the demo.

**Repo:** https://github.com/mikomeller/cardiovascular_flower

## Slide outline (6 slides)
1. **Problem:** aortic decisions rest on a ruler and a catheter. CFD exists, but takes days per case and varies between teams.
2. **Solution:** one request → Nemotron agent → physics tools → validated report (show the README diagram).
3. **Live demo:** terminal trace, then the diverged run and the agent's recovery.
4. **Results:** `report.md` table, pressure-drop plot, validation table with confidence.
5. **Why Nemotron + Flower:** tool use, long context, optional vision on CFD figures. AgentApp now, federated surrogates next.
6. **Market and next steps:** device makers and pharma first. AortaCFD/OpenFOAM adapter, surrogates, wearables.

## Demo video script (≈ 2 min, screen recording)
1. (10 s) README: "CardioFlow Agent, research use only."
2. (40 s) `uv run cardioflow --backend nebius --case 0014_H_AO_COA`. Show the step trace: plan → geometry → **diverged run → check_log → re-run at CFL 0.8** → ROM → validate → vision.
3. (40 s) Open `runs/.../report.md`: key results, validation table, plots, the Nemotron summary and the vision interpretation.
4. (20 s) `--case BPM120`: the validation flags disagreement with the 3D benchmark and recommends high-fidelity CFD.
5. (10 s) Flower AgentApp (`flower_agent/agent_app.py`) and the roadmap.

## Final checklist (owner)
- [ ] `export NEBIUS_API_KEY=...` and `uv sync` then `uv run cardioflow --backend nebius --list-models` shows a Nemotron id
- [ ] Live run for both cases; keep `runs/` output for the video (optional: commit one report as evidence)
- [ ] `git add -A && git commit -m "CardioFlow Agent hackathon build" && git push`
- [ ] Make the repo public: GitHub → Settings → General → Danger Zone → Change visibility → Public
- [ ] Record the video, paste the form text, submit before 15:00 CET
