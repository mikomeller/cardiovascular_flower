"""
Author:   Miko Meller
Version:  0.1.0
Purpose:  Report generator: plots (area profile, pressure-drop waveform, 1D pressure traces) and a Markdown
          scientific summary with metrics, validation table, agent trace and the model's interpretation.
Filename: report.py
Pathname: cardiovascular_flower/src/cardioflow/report.py
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def make_plots(out: Path, geom: dict, rom: dict, repair: dict | None, wave: dict | None) -> list[str]:
    out.mkdir(parents=True, exist_ok=True)
    files = []
    if len(geom["_s"]):
        fig, ax = plt.subplots(figsize=(6, 3.2))
        ax.plot(geom["_s"] * 1e3, geom["_area"] * 1e6, color="#b03030")
        ax.axhline(geom["reference_area_mm2"], ls="--", color="grey", lw=1, label="reference area")
        ax.set_xlabel("distance from descending outlet [mm]")
        ax.set_ylabel("lumen area [mm²]")
        ax.set_title("Descending aorta area profile (from STL)")
        ax.legend()
        fig.tight_layout()
        fig.savefig(out / "area_profile.png", dpi=130)
        plt.close(fig)
        files.append("area_profile.png")
    fig, ax = plt.subplots(figsize=(6, 3.2))
    ax.plot(rom["_t"], rom["_dp_mmHg"], label="baseline", color="#b03030")
    if repair:
        ax.plot(repair["_t"], repair["_dp_mmHg"], label="virtual repair", color="#2a7ab0")
    ax.axhline(20, ls=":", color="k", lw=1, label="20 mmHg reference")
    ax.set_xlabel("time [s]")
    ax.set_ylabel("pressure drop [mmHg]")
    ax.set_title("Coarctation pressure drop over the cardiac cycle (ROM)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out / "pressure_drop.png", dpi=130)
    plt.close(fig)
    files.append("pressure_drop.png")
    if wave and wave.get("status") == "converged" and "_t" in wave:
        fig, ax = plt.subplots(figsize=(6, 3.2))
        ax.plot(wave["_t"], wave["_p_in"], label="proximal")
        ax.plot(wave["_t"], wave["_p_out"], label="distal")
        ax.set_xlabel("time [s]")
        ax.set_ylabel("model pressure [mmHg]")
        ax.set_title("1D pulse-wave model (last cycle)")
        ax.legend()
        fig.tight_layout()
        fig.savefig(out / "wave1d.png", dpi=130)
        plt.close(fig)
        files.append("wave1d.png")
    return files


def _pub(d: dict | None) -> dict:
    return {k: (float(v) if hasattr(v, "dtype") else v) for k, v in (d or {}).items() if not k.startswith("_")}


def write_report(out: Path, request: str, case_summary: dict, geom: dict, rom: dict, repair: dict | None,
                 wave: dict | None, validation: dict, images: list[str], interpretation: str,
                 summary: str, trace: list[dict], backend: str) -> Path:
    r, g = _pub(rom), _pub(geom)
    rows = "\n".join(f"| {c['check']} | **{c['status'].upper()}** | {c['detail']} |" for c in validation["checks"])
    trace_md = "\n".join(f"{i + 1}. `{t['tool']}` {json.dumps(t.get('args', {}))} → {t.get('status', '')}"
                         for i, t in enumerate(trace))
    imgs = "\n".join(f"![{f}]({f})" for f in images)
    md = f"""# CardioFlow Agent report: {case_summary['case_id']}

> **Research use only.** Not a medical device and not for clinical decisions.
> LLM backend: `{backend}`. Physics solvers are the source of truth. The LLM plans, calls tools and explains.

**Request:** {request}

## Scientific summary
{summary}

## Key results
| Quantity | Baseline | Virtual repair |
|---|---|---|
| Peak pressure drop (ROM) [mmHg] | {r['pressure_drop_peak_mmHg']} | {_pub(repair).get('pressure_drop_peak_mmHg', '–')} |
| Mean pressure drop (ROM) [mmHg] | {r['pressure_drop_mean_mmHg']} | {_pub(repair).get('pressure_drop_mean_mmHg', '–')} |
| Modified Bernoulli peak [mmHg] | {r['modified_bernoulli_peak_mmHg']} | – |
| Peak velocity at throat [m/s] | {r['peak_velocity_throat_m_s']} | – |
| WSS at throat, mean / peak [Pa] | {r['wss_throat_mean_Pa']} / {r['wss_throat_peak_Pa']} | – |
| WSS ascending aorta, mean / peak [Pa] | {r['wss_ascending_mean_Pa']} / {r['wss_ascending_peak_Pa']} | – |
| Reynolds (throat, peak) / Womersley (ascending) | {r['reynolds_throat_peak']} / {r['womersley_ascending']} | – |

**Geometry:** throat {g['throat_diameter_mm']} mm vs reference {g['reference_diameter_mm']} mm \
({g['diameter_stenosis_pct']} % diameter stenosis, length ≈ {g['stenosis_length_mm']} mm, \
{g['throat_position_mm_from_desc_outlet']} mm from the descending outlet). Source: {g['source']}.

**Context:** {r['clinical_context']}

## Validation (confidence: **{validation['confidence'].upper()}**)
| Check | Status | Detail |
|---|---|---|
{rows}

**Recommendation:** {validation['recommendation']}

## Plots
{imgs}

## Vision-model interpretation of reference CFD figure
{interpretation or '_not run_'}

## Agent trace
{trace_md}

## Case inputs
```json
{json.dumps(case_summary, indent=2)}
```
"""
    path = out / "report.md"
    path.write_text(md)
    return path
