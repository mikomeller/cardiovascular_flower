"""
Author:   Miko Meller
Version:  0.1.0
Purpose:  Physics validation layer: explicit checks before any result is accepted (mass conservation,
          solver stability, plausible ranges, model-vs-model consistency, benchmark vs high-fidelity CFD).
          Produces a confidence summary. Results are never accepted on the model's word alone.
Filename: validation.py
Pathname: cardiovascular_flower/src/cardioflow/validation.py
"""
from __future__ import annotations

import json
from pathlib import Path


def _chk(name: str, status: str, detail: str) -> dict:
    return {"check": name, "status": status, "detail": detail}


def validate(case_id: str, geom: dict, rom: dict, wave: dict | None, cases_dir: str | Path) -> dict:
    checks = []
    # 1 solver stability + mass conservation (1D wave solver)
    if wave is None:
        checks.append(_chk("1D solver run", "warn", "no stable 1D run available"))
    elif wave["status"] != "converged":
        checks.append(_chk("1D solver stability", "fail", f"run diverged at CFL={wave['cfl']}"))
    else:
        err = wave.get("mass_conservation_error_pct", 100.0)
        checks.append(_chk("1D solver stability", "pass", f"converged at CFL={wave['cfl']} (<=1.0)"))
        checks.append(_chk("Mass conservation (last cycle)", "pass" if err < 1 else "warn" if err < 5 else "fail",
                           f"error {err:.3f} % (in {wave['inflow_volume_last_cycle_mL']} mL, "
                           f"out {wave['outflow_volume_last_cycle_mL']} mL)"))
    # 2 plausible ranges
    dp = rom["pressure_drop_peak_mmHg"]
    v = rom["peak_velocity_throat_m_s"]
    w = rom["wss_throat_peak_Pa"]
    checks.append(_chk("Pressure drop range", "pass" if 0 <= dp <= 150 else "fail", f"peak {dp} mmHg (0-150)"))
    checks.append(_chk("Velocity range", "pass" if 0 < v <= 7 else "fail", f"throat peak {v} m/s (<= 7)"))
    checks.append(_chk("WSS range", "pass" if 0 <= w <= 60 else "warn", f"throat peak {w} Pa (0-60)"))
    re_ = rom["reynolds_throat_peak"]
    checks.append(_chk("Flow regime", "pass" if re_ < 2300 else "warn",
                       f"Re_throat {re_:.0f}; >2300 means transitional jet, ROM/Poiseuille WSS less reliable"))
    # 3 consistency between independent reduced models
    b = rom["modified_bernoulli_peak_mmHg"]
    ratio = (max(dp, b) / max(min(dp, b), 1e-6)) if min(dp, b) > 0 else 99
    checks.append(_chk("Young-Tsai vs modified Bernoulli", "pass" if ratio <= 2 else "warn",
                       f"{dp} vs {b} mmHg (ratio {ratio:.1f}; <=2 accepted)"))
    # 4 geometry sanity
    checks.append(_chk("Geometry extraction", "pass" if geom["profile_points"] >= 20 else "warn",
                       f"{geom['profile_points']} slices, source: {geom['source']}"))
    # 5 benchmark vs high-fidelity 3D CFD (AortaCFD reference values) if available
    ref_file = Path(cases_dir) / "expected_values_aortacfd.json"
    if ref_file.exists():
        ref = json.loads(ref_file.read_text()).get("cases", {}).get(case_id)
        if ref:
            prof = next((v for v in ref.values() if isinstance(v, dict) and "expected" in v), {})
            exp = prof.get("expected", {}).get("pressure_drop_mean_mmhg", {}).get("value")
            if exp:
                got = rom["pressure_drop_mean_mmHg"]
                rel = abs(got - exp) / exp
                checks.append(_chk("Benchmark vs 3D CFD (AortaCFD, mean dP)",
                                   "pass" if rel <= 0.3 else "warn",
                                   f"ROM {got} vs 3D {exp} mmHg (rel. diff {rel * 100:.0f} %; <=30 % accepted)"))
    n_fail = sum(c["status"] == "fail" for c in checks)
    n_warn = sum(c["status"] == "warn" for c in checks)
    level = "low" if n_fail else "medium" if n_warn >= 2 else "high"
    rec = ("Results usable for research triage." if level == "high" else
           "Use with care; confirm with high-fidelity 3D CFD (AortaCFD/OpenFOAM) before any conclusion."
           if level == "medium" else "Do not use; fix failed checks and re-run.")
    return {"checks": checks, "passed": sum(c["status"] == "pass" for c in checks), "warnings": n_warn,
            "failed": n_fail, "confidence": level, "recommendation": rec,
            "disclaimer": "Research use only. Not a medical device; not for clinical decisions."}
