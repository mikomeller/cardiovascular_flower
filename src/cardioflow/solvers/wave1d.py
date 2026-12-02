"""
Author:   Miko Meller
Version:  0.1.0
Purpose:  Linearised 1D pulse-wave solver (mass + momentum with Poiseuille friction) along the measured
          descending-aorta area profile, explicit Lax-Friedrichs scheme. Writes an OpenFOAM-style log
          (step, residual, CFL). With CFL > 1 the scheme genuinely diverges - used to demonstrate the
          agent's monitoring and recovery loop, and to check mass conservation when stable.
Filename: wave1d.py
Pathname: cardiovascular_flower/src/cardioflow/solvers/wave1d.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

from ..case import Case

MMHG = 133.322


def run_wave1d(case: Case, geom: dict, log_path: str | Path, cfl: float = 0.8,
               wave_speed: float = 5.0, n_cycles: int = 2, nx: int = 121) -> dict:
    s, a_prof = geom["_s"], geom["_area"]
    if len(s) < 10:
        s = np.linspace(0, 0.1, 20)
        a_prof = np.full_like(s, geom["_a_ref"])
    x = np.linspace(s[0], s[-6] if len(s) > 12 else s[-1], nx)
    area = np.interp(x, s, a_prof)[::-1]  # x = 0 at the arch side (proximal), flow towards the outlet
    dx = x[1] - x[0]
    rho, mu, c = case.rho, case.mu, wave_speed
    comp = area / (rho * c**2)  # compliance per unit length
    r_out = case.outlet_R.get(case.desc_outlet) or 1.0e8
    dt = cfl * dx / c
    period = case.period
    steps = int(n_cycles * period / dt)
    q_in = case.split[case.desc_outlet] * case.q
    p = np.zeros(nx)
    q = np.zeros(nx)
    friction = 8 * np.pi * mu / (rho * area)
    z_in, z_out = rho * c / area[0], rho * c / area[-1]
    log = [f"// cardioflow wave1d  nx={nx} dx={dx:.4e} m  dt={dt:.4e} s  CFL={cfl:.2f}  c={c} m/s  steps={steps}"]
    status, residual = "converged", 0.0
    flux_in = flux_out = 0.0
    vol0 = vol1 = None
    p_in_hist, p_out_hist, t_hist = [], [], []
    for n in range(1, steps + 1):
        t = n * dt
        pn, qn = p.copy(), q.copy()
        p[1:-1] = 0.5 * (pn[2:] + pn[:-2]) - dt / (2 * dx) * (qn[2:] - qn[:-2]) / comp[1:-1]
        q[1:-1] = (0.5 * (qn[2:] + qn[:-2]) - dt / (2 * dx) * area[1:-1] / rho * (pn[2:] - pn[:-2])
                   - dt * friction[1:-1] * qn[1:-1])
        # characteristic (Riemann-invariant) boundary conditions, stable for any terminal resistance
        q[0] = np.interp(t % period, case.t - case.t[0], q_in)
        p[0] = (p[1] - z_in * q[1]) + z_in * q[0]
        w_plus = p[-2] + z_out * q[-2]
        q[-1] = w_plus / (r_out + z_out)
        p[-1] = r_out * q[-1]
        residual = float(np.linalg.norm(p - pn) / (np.linalg.norm(pn) + 1e-12))
        if not np.all(np.isfinite(p)) or np.max(np.abs(p)) > 1e9:
            log.append(f"step {n:7d}  t={t:.5f}  residual=nan  CFL={cfl:.2f}")
            log.append(f"--> FATAL ERROR: solution diverged (non-finite or exploding pressure) at step {n}, "
                       f"t={t:.5f} s. Courant number {cfl:.2f} exceeds the explicit stability limit 1.0.")
            status = "diverged"
            break
        if t >= (n_cycles - 1) * period:
            if vol0 is None:
                vol0 = float(np.sum(comp * p) * dx)
            flux_in += q[0] * dt
            flux_out += q[-1] * dt
            p_in_hist.append(p[0])
            p_out_hist.append(p[-1])
            t_hist.append(t)
        if n % max(1, steps // 20) == 0:
            log.append(f"step {n:7d}  t={t:.5f}  residual={residual:.3e}  CFL={cfl:.2f}  "
                       f"pmax={np.max(p) / MMHG:8.2f} mmHg")
    else:
        vol1 = float(np.sum(comp * p) * dx)
        log.append("End: run completed.")
    Path(log_path).write_text("\n".join(log) + "\n")
    out = {"status": status, "cfl": cfl, "dt_s": dt, "steps_planned": steps, "log_path": str(log_path)}
    if status == "converged" and vol0 is not None:
        storage = vol1 - vol0
        err = abs(flux_in - flux_out - storage) / max(abs(flux_in), 1e-12) * 100
        out.update({
            "mass_conservation_error_pct": round(err, 3),
            "inflow_volume_last_cycle_mL": round(flux_in * 1e6, 3),
            "outflow_volume_last_cycle_mL": round(flux_out * 1e6, 3),
            "_t": np.asarray(t_hist), "_p_in": np.asarray(p_in_hist) / MMHG,
            "_p_out": np.asarray(p_out_hist) / MMHG,
        })
    return out
