# CardioFlow Agent report: 0014_H_AO_COA

> **Research use only.** Not a medical device and not for clinical decisions.
> LLM backend: `nebius:nvidia/nemotron-3-super-120b-a12b + vision:nvidia/Nemotron-3.5-Super-VL`. Physics solvers are the source of truth. The LLM plans, calls tools and explains.

**Request:** Simulate the blood flow through this patient's aorta and calculate pressure gradient, velocity distribution and wall shear stress.

## Scientific summary
**Summary for case 0014_H_AO_COA**

The aortic geometry shows a focal narrowing (throat diameter ≈ 8.6 mm) within a 18 mm long segment, representing a diameter stenosis of ~23 % relative to the upstream reference diameter of 11.1 mm. Using the measured inflow waveform (mean 2.69 L/min, peak 9.91 L/min, HR 71 bpm) and blood properties (ρ = 1060 kg/m³, μ = 0.004 Pa·s), the 1‑D pulse‑wave solver converged with excellent mass conservation (error 0.006 %). Reduced‑order modeling predicts a peak systolic pressure gradient across the coarctation of only **4.08 mmHg** (mean 0.62 mmHg) in the baseline state, with a corresponding peak jet velocity of **1.73 m/s** at the throat and time‑averaged wall shear stress (WSS) of **1.74 Pa** (peak 6.41 Pa). After virtual repair (stenosis removed), the gradient falls to **2.34 mmHg** peak (mean 0.04 mmHg) and throat WSS drops to a mean of **0.81 Pa** (peak 2.98 Pa), indicating a substantial hemodynamic improvement. The Reynolds number at the throat peaks at ~3900, placing the flow in a transitional regime where the ROM‑based WSS estimates may be less reliable, though all other validation checks (pressure, velocity ranges, Young‑Tsai vs. Bernoulli ratio) pass. Overall, the simulation suggests a mild‑to‑moderate coarctation that would likely fall below common catheter‑based intervention thresholds (>20 mmHg peak‑to‑peak gradient), but the localized elevation of WSS could still contribute to endothelial mechanobiological responses. Confidence in the predicted pressure drop and flow distribution is high, while quantitative WSS values should be interpreted with caution due to transitional flow effects. These results are intended for research triage only and not for clinical decision‑making.

## Key results
| Quantity | Baseline | Virtual repair |
|---|---|---|
| Peak pressure drop (ROM) [mmHg] | 4.08 | 2.34 |
| Mean pressure drop (ROM) [mmHg] | 0.62 | 0.04 |
| Modified Bernoulli peak [mmHg] | 7.64 | – |
| Peak velocity at throat [m/s] | 1.728 | – |
| WSS at throat, mean / peak [Pa] | 1.74 / 6.41 | – |
| WSS ascending aorta, mean / peak [Pa] | 0.59 / 2.18 | – |
| Reynolds (throat, peak) / Womersley (ascending) | 3946.0 / 10.21 | – |

**Geometry:** throat 8.62 mm vs reference 11.13 mm (22.6 % diameter stenosis, length ≈ 18.0 mm, 131.0 mm from the descending outlet). Source: STL area profile (marching slices from descending outlet).

**Context:** Guideline intervention threshold for CoA is a peak-to-peak gradient > 20 mmHg (catheter). ROM gives an instantaneous estimate - research use only.

## Validation (confidence: **HIGH**)
| Check | Status | Detail |
|---|---|---|
| 1D solver stability | **PASS** | converged at CFL=0.5 (<=1.0) |
| Mass conservation (last cycle) | **PASS** | error 0.006 % (in 23.262 mL, out 23.242 mL) |
| Pressure drop range | **PASS** | peak 4.08 mmHg (0-150) |
| Velocity range | **PASS** | throat peak 1.728 m/s (<= 7) |
| WSS range | **PASS** | throat peak 6.41 Pa (0-60) |
| Flow regime | **WARN** | Re_throat 3946; >2300 means transitional jet, ROM/Poiseuille WSS less reliable |
| Young-Tsai vs modified Bernoulli | **PASS** | 4.08 vs 7.64 mmHg (ratio 1.9; <=2 accepted) |
| Geometry extraction | **PASS** | 140 slices, source: STL area profile (marching slices from descending outlet) |

**Recommendation:** Results usable for research triage.

## Plots
![area_profile.png](area_profile.png)
![pressure_drop.png](pressure_drop.png)
![wave1d.png](wave1d.png)

## Vision-model interpretation of reference CFD figure
**Figure:** `pipeline_pressure.png`

_(vision model: nvidia/Nemotron-3.5-Super-VL)_

Based on the provided image and its legend:

**Quantity and Units:**
The figure displays the static pressure field, labeled as **p (mmHg)** on the color bar. The scale ranges from **0 mmHg** (dark purple) to **40 mmHg** (yellow).

**Distribution of Values:**
*   **High Values:** The aortic arch and the branching vessels at the top are colored bright yellow, indicating high pressure values near the maximum of the scale (~40 mmHg).

## Agent trace
1. `inspect_case` {"case": "0014_H_AO_COA"} → ok
2. `geometry_metrics` {"case": "0014_H_AO_COA"} → ok
3. `run_wave1d` {"case": "0014_H_AO_COA", "cfl": 0.5} → converged
4. `run_rom` {"case": "0014_H_AO_COA", "scenario": "baseline"} → ok
5. `run_rom` {"case": "0014_H_AO_COA", "scenario": "virtual_repair"} → ok
6. `validate` {"case": "0014_H_AO_COA"} → ok
7. `interpret_image` {} → ok

## Case inputs
```json
{
  "case_id": "0014_H_AO_COA",
  "rho_kg_m3": 1060.0,
  "mu_Pa_s": 0.004,
  "cardiac_period_s": 0.845,
  "heart_rate_bpm": 71.0,
  "mean_inflow_L_min": 2.694,
  "peak_inflow_L_min": 9.908,
  "inlet_diameter_mm": 14.55,
  "outlets": {
    "outlet1": 4.82,
    "outlet2": 5.24,
    "outlet3": 5.31,
    "outlet4": 3.21,
    "outlet5": 9.88
  },
  "descending_outlet": "outlet5",
  "flow_split": {
    "outlet1": 0.156,
    "outlet2": 0.1,
    "outlet3": 0.1,
    "outlet4": 0.034,
    "outlet5": 0.611
  },
  "flow_split_method": "RCR resistances (Rp+Rd), parallel split",
  "clinical_data": {
    "sex": "Male",
    "age": 5,
    "BSA": 0.69,
    "cardiac_index": 3.51
  }
}
```
