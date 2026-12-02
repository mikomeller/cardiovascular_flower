# CardioFlow Agent report: 0014_H_AO_COA

> **Research use only.** Not a medical device and not for clinical decisions.
> LLM backend: `mock (offline, no LLM)`. Physics solvers are the source of truth. The LLM plans, calls tools and explains.

**Request:** Simulate the blood flow through this patient's aorta and calculate pressure gradient, velocity distribution and wall shear stress.

## Scientific summary
Estimated peak/mean coarctation pressure drop 4.08/0.62 mmHg (modified Bernoulli 7.64 mmHg); throat 8.62 mm (22.6 % diameter stenosis). Throat WSS mean/peak 1.74/6.41 Pa. Virtual repair lowers the peak drop to 2.34 mmHg. Validation: 7 passed, 1 warnings, 0 failed - confidence high. Results usable for research triage. (offline mock summary, no LLM)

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
| 1D solver stability | **PASS** | converged at CFL=0.8 (<=1.0) |
| Mass conservation (last cycle) | **PASS** | error 0.003 % (in 23.262 mL, out 23.24 mL) |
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

[mock backend: image pipeline_pressure.png was not sent to a vision model]

## Agent trace
1. `list_cases` {} → ok
2. `inspect_case` {"case": "0014_H_AO_COA"} → ok
3. `geometry_metrics` {"case": "0014_H_AO_COA"} → ok
4. `run_wave1d` {"case": "0014_H_AO_COA", "cfl": 1.6} → diverged
5. `check_log` {} → diverged
6. `run_wave1d` {"case": "0014_H_AO_COA", "cfl": 0.8} → converged
7. `check_log` {} → ok
8. `run_rom` {"case": "0014_H_AO_COA"} → ok
9. `run_rom` {"case": "0014_H_AO_COA", "scenario": "virtual_repair"} → ok
10. `validate` {"case": "0014_H_AO_COA"} → ok
11. `interpret_image` {} → ok
12. `write_report` {"case": "0014_H_AO_COA"} → report will be written after the final summary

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
