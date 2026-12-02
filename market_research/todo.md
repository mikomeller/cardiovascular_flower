<!--
Author:    Miko Meller
Version:   0.1.2
Purpose:   Task plan and progress tracker for the CardioFlow Agent market-needs research
Filename:  todo.md
Pathname:  cardiovascular_flower/market_research/todo.md
-->

# Market Needs Research: Task Plan

Scope decisions (2026-12-02): **full analysis**, **global with an EU/Germany focus**, English, Markdown only.
Constraint: no new folders in the project root, so this plan lives here instead of in `doc/tasks/todo.md`.
Redirect (2026-12-02, mid-task): focus on **who buys a trained cardiovascular model**, with **wearable / smartwatch data** as the continuous input.

## Inputs read
- [x] `project_description/cardioflow_agent_flower_hackathon.pdf`
- [x] `project_description/00_README_Data_Checklist_Today.pdf`

## Research
- [x] Clinical burden: CVD and aortic disease (coarctation, aneurysm, stenosis), decision thresholds (pressure gradient, WSS)
- [x] Pain points of current patient-specific CFD (time, expertise, reproducibility)
- [x] Customer segments and their needs (research labs, hospitals, medtech, pharma/CRO)
- [x] Market sizing: digital twins in healthcare, in-silico trials, AI in cardiology, FFR-CT reference market
- [x] Competitor landscape (commercial and open source), checked vendor by vendor
- [x] Regulation and adoption drivers: FDA modeling-credibility guidance / ASME V&V 40, EU MDR, EU AI Act, EHDS, GDPR
- [x] Reimbursement precedents (FFR-CT CPT 75580)
- [x] Wearables: cuffless BP, ECG, PWV, hypertension alerts, and their regulatory and accuracy status
- [x] Buyers of the trained model: device makers, pharma/CROs, clinics/telemonitoring, wearable makers, insurers, DiGA, consortia, acquirers
- [x] Payment routes: US RPM 2026 codes, German heart-failure telemonitoring, DiGA, GeDIG draft
- [x] IP check (first pass): Siemens Healthineers US 10,971,271 B2 on blood-flow models personalised from wearable data

## Synthesis and output
- [x] Unmet needs mapped to CardioFlow features
- [x] TAM / SAM / SOM with stated assumptions (arithmetic checked in code)
- [x] Positioning, business-model options, risks, "why now"
- [x] New section 1: buyer map, wearable reality check, pricing, data and money flow
- [x] Write `market_research/market_needs.md` (header, 3 Mermaid diagrams, 62 sources)

## Verification
- [x] Every figure in the body traced to a numbered source (cross-check by script: no missing or unused source numbers)
- [x] TAM/SAM/SOM arithmetic re-run in Python
- [x] Markdown tables: consistent column counts (script check)
- [x] Mermaid blocks parse (mermaid 11 parser: 3/3 OK)
- [x] No new root folders created

## Results
- `market_needs.md` v0.1.2 (477 lines; v0.1.2 = header `Pathname` updated after the folder was renamed to `cardiovascular_flower`). Main finding: the first paying buyers of a trained aortic model are **device makers** and **pharma/CROs**. Clinics and telemonitoring follow after CE marking. Wearable makers are partners first. Insurers and DiGA come in phase 3.
- Key caveats: cuffless BP is good enough for trends, not for clinical decisions (ESC 2026). A freedom-to-operate check on the Siemens patent is needed. All [A] assumptions still need validating in interviews (hypotheses H1–H8).

## Open next steps (not started)
- [ ] 10–15 validation interviews (H1–H8)
- [ ] Formal freedom-to-operate review by a patent attorney
