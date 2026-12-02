"""
Author:   Miko Meller
Version:  0.1.0
Purpose:  Fast reduced-order hemodynamics (< 1 s): Young-Tsai stenosis pressure-drop model over the cardiac
          cycle, simplified-Bernoulli cross-check, Poiseuille wall shear stress, Reynolds and Womersley
          numbers, and a "virtual repair" scenario. Research use only - not a diagnostic device.
Filename: rom.py
Pathname: cardiovascular_flower/src/cardioflow/solvers/rom.py
"""
from __future__ import annotations

import numpy as np

from ..case import Case

MMHG = 133.322  # Pa per mmHg
KT, KU = 1.52, 1.2  # Young & Tsai (1973) turbulent and inertial coefficients


def run_rom(case: Case, geom: dict, scenario: str = "baseline") -> dict:
    """Pressure drop across the coarctation over one cycle (SI internally, clinical units out)."""
    rho, mu = case.rho, case.mu
    a0 = geom["_a_ref"]
    a1 = a0 if scenario == "virtual_repair" else geom["_a_min"]
    length = geom["_length"]
    d0 = 2 * np.sqrt(a0 / np.pi)
    f_desc = case.split[case.desc_outlet]
    t = case.t
    q_desc = f_desc * case.q
    u0 = q_desc / a0
    dudt = np.gradient(u0, t)
    kv = 32.0 * (length / d0) * (a0 / a1) ** 2
    dp = kv * mu * u0 / d0 + 0.5 * KT * rho * (a0 / a1 - 1) ** 2 * u0 * np.abs(u0) + KU * rho * length * dudt
    v_throat = q_desc / a1
    i_pk = int(np.argmax(v_throat))
    bernoulli_peak = 4.0 * (v_throat[i_pk] ** 2 - u0[i_pk] ** 2)  # modified Bernoulli 4(v2^2 - v1^2), mmHg

    # Poiseuille WSS estimates (lower bound in jets / disturbed flow)
    r_in = case.caps[case.inlet]["diameter"] / 2
    r_th = np.sqrt(a1 / np.pi)

    def wss(q, r):
        return 4 * mu * q / (np.pi * r**3)

    omega = 2 * np.pi / case.period
    re_peak = rho * float(np.max(v_throat)) * 2 * r_th / mu
    return {
        "scenario": scenario,
        "model": "Young-Tsai lumped stenosis (viscous + convective + inertial) over measured inflow waveform",
        "descending_flow_fraction": round(f_desc, 3),
        "pressure_drop_peak_mmHg": round(float(np.max(dp)) / MMHG, 2),
        "pressure_drop_mean_mmHg": round(float(np.trapezoid(dp, t) / (t[-1] - t[0])) / MMHG, 2),
        "modified_bernoulli_peak_mmHg": round(float(bernoulli_peak), 2),
        "peak_velocity_throat_m_s": round(float(np.max(v_throat)), 3),
        "mean_velocity_throat_m_s": round(float(np.mean(v_throat)), 3),
        "peak_velocity_ascending_m_s": round(float(np.max(case.q)) / case.caps[case.inlet]["area"], 3),
        "wss_ascending_mean_Pa": round(float(wss(np.mean(case.q), r_in)), 2),
        "wss_ascending_peak_Pa": round(float(wss(np.max(case.q), r_in)), 2),
        "wss_throat_mean_Pa": round(float(wss(np.mean(q_desc), r_th)), 2),
        "wss_throat_peak_Pa": round(float(wss(np.max(q_desc), r_th)), 2),
        "reynolds_throat_peak": round(re_peak, 0),
        "womersley_ascending": round(r_in * np.sqrt(omega * rho / mu), 2),
        "clinical_context": "Guideline intervention threshold for CoA is a peak-to-peak gradient > 20 mmHg "
                            "(catheter). ROM gives an instantaneous estimate - research use only.",
        "_t": t,
        "_dp_mmHg": dp / MMHG,
        "_q_desc": q_desc,
    }
