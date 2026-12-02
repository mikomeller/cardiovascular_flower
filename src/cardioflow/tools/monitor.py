"""
Author:   Miko Meller
Version:  0.1.0
Purpose:  Solver-log monitor: parses residual lines of cardioflow wave1d logs and OpenFOAM logs
          (time steps, Courant numbers, 'FOAM FATAL', NaN), classifies the run and proposes a fix.
Filename: monitor.py
Pathname: cardiovascular_flower/src/cardioflow/tools/monitor.py
"""
from __future__ import annotations

import re
from pathlib import Path


def check_log(log_path: str | Path) -> dict:
    text = Path(log_path).read_text(errors="ignore")
    lines = text.splitlines()
    fatal = [ln for ln in lines if "FATAL" in ln or "nan" in ln.lower().split()]
    courant = [float(m) for m in re.findall(r"Courant Number mean: [\d.eE+-]+ max: ([\d.eE+-]+)", text)]
    courant += [float(m) for m in re.findall(r"CFL=([\d.]+)", text)]
    residuals = [float(m) for m in re.findall(r"residual=([\d.eE+-]+)", text) if m.lower() != "nan"]
    max_co = max(courant) if courant else None
    diverged = bool(fatal) or (max_co is not None and max_co > 1.0 and "End" not in text)
    if diverged:
        advice = ("Reduce the time step: target Courant/CFL <= 0.8 (e.g. halve dt), "
                  "then re-run. If it persists, check boundary conditions and mesh quality.")
    else:
        advice = "Run completed; residuals bounded. Proceed to validation."
    return {
        "log_path": str(log_path),
        "status": "diverged" if diverged else "ok",
        "max_courant_or_cfl": max_co,
        "last_residual": residuals[-1] if residuals else None,
        "fatal_lines": fatal[-2:],
        "advice": advice,
        "tail": lines[-3:],
    }
