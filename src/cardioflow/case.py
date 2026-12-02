"""
Author:   Miko Meller
Version:  0.1.0
Purpose:  Load a patient/synthetic case folder in AortaCFD format (config.json, inflow CSV, STL patches)
          and derive physiological inputs: blood properties, inflow waveform, outlet flow split.
Filename: case.py
Pathname: cardiovascular_flower/src/cardioflow/case.py
"""
from __future__ import annotations

import csv
import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .io_stl import cap_metrics, read_stl

CGS_R_TO_SI = 1e5  # dyne*s/cm^5 -> Pa*s/m^3


@dataclass
class Case:
    case_id: str
    path: Path
    rho: float
    mu: float
    scale: float
    inlet: str
    outlets: list[str]
    wall: str
    t: np.ndarray
    q: np.ndarray
    split: dict[str, float]
    split_method: str
    desc_outlet: str
    caps: dict[str, dict] = field(default_factory=dict)
    outlet_R: dict[str, float] = field(default_factory=dict)
    config: dict = field(default_factory=dict)

    @property
    def period(self) -> float:
        return float(self.t[-1] - self.t[0])

    def summary(self) -> dict:
        return {
            "case_id": self.case_id,
            "rho_kg_m3": self.rho,
            "mu_Pa_s": round(self.mu, 6),
            "cardiac_period_s": round(self.period, 4),
            "heart_rate_bpm": round(60.0 / self.period, 1),
            "mean_inflow_L_min": round(float(np.mean(self.q)) * 6e4, 3),
            "peak_inflow_L_min": round(float(np.max(self.q)) * 6e4, 3),
            "inlet_diameter_mm": round(self.caps[self.inlet]["diameter"] * 1e3, 2),
            "outlets": {o: round(self.caps[o]["diameter"] * 1e3, 2) for o in self.outlets},
            "descending_outlet": self.desc_outlet,
            "flow_split": {o: round(f, 3) for o, f in self.split.items()},
            "flow_split_method": self.split_method,
            "clinical_data": self.config.get("case_info", {}).get("clinical_data", {}),
        }


def _read_flow_csv(path: Path) -> tuple[np.ndarray, np.ndarray]:
    rows = []
    with open(path, newline="") as f:
        for r in csv.reader(f):
            try:
                rows.append((float(r[0]), float(r[1])))
            except (ValueError, IndexError):
                continue
    arr = np.asarray(rows)
    return arr[:, 0], arr[:, 1]


def list_cases(cases_dir: str | Path) -> list[str]:
    d = Path(cases_dir)
    return sorted(p.name for p in d.iterdir() if (p / "config.json").exists())


def load_case(cases_dir: str | Path, case_id: str) -> Case:
    path = Path(cases_dir) / case_id
    cfg = json.loads((path / "config.json").read_text())
    tp = cfg["physics"]["transport_properties"]
    rho = float(tp["rho"])
    mu = float(tp["nu"]) * rho
    g = cfg.get("geometry", {})
    scale = float(g.get("scale_factor", 1.0))
    inlet = g.get("inlet_keywords_ordered", "inlet")
    outlets = list(g.get("outlet_keywords_ordered", []))
    wall = g.get("wall_keywords_ordered", "wall_aorta")
    bc = cfg.get("boundary_conditions", {})
    t, q = _read_flow_csv(path / bc["inlet"]["csv_file"])

    caps = {n: cap_metrics(read_stl(path / f"{n}.stl") * scale) for n in [inlet, *outlets]}

    # outlet flow split: RCR resistances if present, else Murray's law (Q ~ D^3)
    params = bc.get("outlets", {}).get("windkessel_settings", {}).get("outlet_parameters", {})
    outlet_R: dict[str, float] = {}
    for o in outlets:
        cgs = params.get(o, {}).get("_cgs")
        if cgs:
            outlet_R[o] = (float(cgs["Rp"]) + float(cgs["Rd"])) * CGS_R_TO_SI
    if len(outlet_R) == len(outlets):
        inv = {o: 1.0 / r for o, r in outlet_R.items()}
        method = "RCR resistances (Rp+Rd), parallel split"
    else:
        inv = {o: caps[o]["diameter"] ** 3 for o in outlets}
        method = "Murray's law (Q proportional to D^3)"
    s = sum(inv.values())
    split = {o: v / s for o, v in inv.items()}

    mapping = g.get("simvascular_face_mapping", {})
    desc = next((k for k, v in mapping.items() if v == "outflow"), None)
    if desc is None:
        desc = max(outlets, key=lambda o: caps[o]["area"])

    return Case(case_id, path, rho, mu, scale, inlet, outlets, wall, t, q, split, method,
                desc, caps, outlet_R, cfg)
