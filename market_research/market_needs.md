<!--
Author:    Miko Meller
Version:   0.1.1
Purpose:   Market-needs analysis for CardioFlow Agent, focused on who buys the trained
           cardiovascular model (with wearable data as input); clinical problem, customer segments,
           market sizing (TAM/SAM/SOM), competitors, regulation, need-to-feature mapping,
           go-to-market, risks and validation plan. Global scope with EU/Germany focus.
Filename:  market_needs.md
Pathname:  cardiovascular-flower/market_research/market_needs.md
-->

# CardioFlow Agent: Market Needs Analysis

| Item | Value |
|---|---|
| Project | CardioFlow Agent (Flower Hackathon), see `project_description/cardioflow_agent_flower_hackathon.pdf` |
| Scope | Global, with emphasis on EU / Germany |
| Status | Desk research, 2 Dec 2026. Not yet validated with customer interviews (see section 14) |
| Focus (v0.1.1) | Who buys a trained cardiovascular model, with smartwatch and wearable data as continuous input (section 1) |
| Method | Public sources (guidelines, peer-reviewed papers, regulators, company filings, market reports). Every figure is numbered against the Sources list at the end. Figures marked **[A]** are our own assumptions. |

---

## 0. Executive summary

> **v0.1.1 focus: who would buy a trained cardiovascular model, with smartwatch and wearable data as the continuous input.** The details are in section 1. Sections 2–15 keep the supporting market, competitor and regulatory analysis.

1. **Who buys (answer first):** (1) aortic and structural-device makers, (2) pharma and CROs, (3) specialist clinics and telemonitoring centres once the model is CE-marked, (4) wearable makers, mainly as partners or licensees, (5) insurers and DiGA makers later. Hospital consortia contribute data through Flower, and large medtech or imaging companies are the likely acquirers (section 1.3).
2. **The product the wearable enables:** a *personal aortic twin*. Geometry comes from one CT. The wearable stream (heart rate, rhythm, calibrated cuffless BP, pulse-wave velocity, activity) then drives the trained model, which returns continuous trends for pressure gradient, WSS and central aortic pressure. Duke already ran smartwatch-driven 3D coronary hemodynamics over 4.5 M heartbeats [53].
3. **Reality check on wearable data:**
   - Heart rate and ECG are mature.
   - Cuffless BP still needs monthly cuff calibration [49][50], and the ESC 2026 statement does not recommend it for clinical decisions [51].
   - Apple's hypertension alert has 41.2 % sensitivity and 92.3 % specificity [48].

   The data are good enough for **trends**, and a physics-constrained model with uncertainty is what turns them into usable aortic numbers.
4. **The need for continuous monitoring is real:**
   - After CoA repair, mean hypertension prevalence is 47.3 % [55], and 40 % of children have masked hypertension [55].
   - About 35 M people worldwide have an AAA [3], and low WSS predicts AAA events [8].
   - Overall, CVD caused 19.2 M deaths in 2023 [1] and cost the EU EUR 282 bn in 2021 [2].
5. **Payment routes exist but are uneven:**
   - US RPM codes cover 2–15 days of data from 2026 [56].
   - In Germany only heart-failure telemonitoring is reimbursed, and only about 19 k of at least 150 k eligible patients were served in 2025 [57].
   - DiGA entry prices average about EUR 595 [58].
   - The GeDIG draft would let insurers use wearable data with consent [59].
6. **People already pay for CFD-derived analytics:** HeartFlow FY2025 revenue was USD 176.0 M, up 40 % [20]. Medtronic paid USD 585 M for CathWorks [23]. No automated, validated aortic-hemodynamics product exists yet (section 6).
7. **Key risks:**
   - **IP:** Siemens Healthineers holds an active US patent on blood-flow modeling personalised from wearable sensor networks [54], so a freedom-to-operate check is needed.
   - **Regulation:** MDR Class IIa+ [30]. EU AI Act duties for medical devices from 2 Aug 2028 [32].
   - **Wearable accuracy** [51].
8. **Recommendation:** sell the surrogate API plus a credibility package to device makers and pharma first. Build calibrated wearable data with Flower consortia and one cuffless-BP partner. Take one clinical indication (follow-up after CoA repair) through CE marking next.

> **Positioning (one line):** CardioFlow Agent links a one-off CT and everyday wearable signals into a validated, physics-constrained aortic twin (pressure gradient, WSS, central pressure, all with uncertainty). Device makers and pharma can license it today, and clinics can use it once it is certified.

---

## 1. Who buys a trained cardiovascular model? (primary focus)

> **Short answer:** the first paying buyers are **aortic and structural-device makers** and **pharma / CROs**. They already have budgets for simulation evidence and trial endpoints, and they can use a research-grade model without waiting for clinical clearance. **Specialist clinics and telemonitoring centres** follow once the model is CE-marked. **Wearable makers** are better treated as data and distribution partners than as early buyers, and **insurers and DiGA makers** come later. **Hospital consortia** contribute data and validation through Flower rather than cash.

### 1.1 What exactly is sold

The trained model is a physics-constrained surrogate. It is trained on AortaCFD/OpenFOAM simulations and, over time, on federated data from hospitals. It is sold in three forms:

| Form | Inputs | Outputs | Typical buyer |
|---|---|---|---|
| **F1 Personal aortic twin** | Aortic geometry from one CT or MRI, plus a continuous wearable stream (heart rate, rhythm, calibrated cuffless BP, pulse-wave velocity, activity) | Trends in CoA pressure gradient, AAA wall shear stress and central aortic pressure, each with uncertainty and a validation flag | Clinics, telemonitoring centres, device makers (post-market), pharma (endpoints) |
| **F2 Surrogate API / licence** | Parameterised geometries and boundary conditions | Fast hemodynamic predictions and sweeps, cross-checked against CFD | Medtech R&D, CROs, academic groups |
| **F3 Population wearable model** | Wearable data only (no imaging) | Risk scores such as estimated aortic stiffness or load | Wearable makers, insurers (screening). The weakest link to CFD and the strongest regulatory and accuracy caveats |

**Why the wearable matters:** a wearable cannot see the aorta, and a CT scan is only a snapshot. The model links the two. It turns everyday signals into the aortic quantities that drive decisions, which neither source can provide alone. Duke's framework showed this is feasible for coronary arteries: it used smartwatch data to drive 3D patient-specific hemodynamics over 4.5 million heartbeats [53].

### 1.2 Is wearable data good enough? (reality check)

| Signal | Devices (examples) | Regulatory / evidence status (Dec 2026) | Use as a model input |
|---|---|---|---|
| Heart rate, rhythm, ECG | Apple Watch, Galaxy Watch, Withings | Mature, regulator-cleared rhythm and ECG features (Apple lists heart-rate and irregular-rhythm notifications, the ECG app and AFib History) [48] | **Good:** sets the cardiac-cycle length and inflow timing |
| Cuffless blood pressure (calibrated) | Aktiia / Hilo: CE Class IIa, FDA OTC clearance Jul 2025, monthly cuff calibration [49]. Samsung: cuff calibration every 28 days, US feature marketed as wellness [50] | The ESC 2026 scientific statement does **not** recommend cuffless BP for clinical decisions [51] | **Usable for trends** and for personalising outlet pressure, with uncertainty. Absolute values need a periodic cuff anchor |
| Hypertension notification | Apple Watch: FDA-cleared Sep 2025, sensitivity 41.2 %, specificity 92.3 % [48] | Screening only. Not for people already diagnosed | A **trigger** for imaging or a model run, not a model input |
| Pulse-wave velocity (arterial stiffness) | Smartwatch PWV estimates. One watch matched reference cfPWV on average (9.06 vs 9.01 m/s, n = 347), but consumer wearable PWV is not interchangeable with cfPWV [52] | Research | **Promising** for aortic compliance and Windkessel parameters |
| Activity / exertion | All wearables | Consumer | Switches the boundary conditions between rest and exercise (the LHMF approach) [53] |
| Aortic geometry | None | n/a | Needs **CT or MRI once**. Wearables cannot replace this |

**Conclusion:** the data are good enough for **trends and personalisation**, not yet for **stand-alone clinical decisions**. A model with physics constraints, uncertainty propagation and validation gates is therefore what makes wearable data usable for aortic decisions. That is CardioFlow's differentiator, and it is also why the first buyers will be research, R&D and trial users.

### 1.3 Buyer map (ranked)

| Rank | Buyer | What they buy | Budget that pays | Evidence that the budget exists | Prerequisites | Time to revenue |
|---|---|---|---|---|---|---|
| **1** | **Aortic and structural-device makers** (stent grafts, CoA stents, TAVI) | F2 for virtual cohorts and sweeps. F1 for wearable-based post-market hemodynamic follow-up of implanted patients | R&D, regulatory, post-market surveillance | FDA guidance on modeling credibility [29]. In-silico trials market USD 3.81 bn (2025) [41]. M&A [19][23] | Credibility evidence (ASME V&V 40). No clinical clearance needed for internal R&D use | 6–18 months |
| **2** | **Pharma / CROs** (cardiovascular, hypertension, aortopathy trials) | F1 outputs as exploratory digital endpoints from wearables (e.g. central aortic pressure or aortic load trends) | Clinical-trial budgets | FDA final guidance on digital health technologies for remote data acquisition (Dec 2023) [61] | Endpoint validation and DHT verification | 12–24 months |
| **3** | **Specialist clinics and telemonitoring centres** (lifelong CoA follow-up, AAA surveillance) | F1 as a service: one CT plus a wearable stream, giving alerts and trend reports | US: RPM codes (device supply about USD 48–52 per month in 2026, plus management time; new 2–15-day code) [56]. Germany: only heart-failure telemonitoring is in the EBM [57] | Mean hypertension prevalence after CoA repair 47.3 % [55]. Masked hypertension in 40 % of children after repair [55]. About 35 M AAA cases globally [3]. Low WSS predicts AAA events [8] | CE Class IIa/IIb, clinical validation, and a German reimbursement route that does not yet exist | 30+ months |
| **4** | **Wearable makers and cuffless-BP specialists** (Apple, Samsung, Withings, Huawei, Aktiia/Hilo) | Licensed feature or SDK ("aortic insights"), or a physics-based check for their own algorithms | Feature differentiation. Health features drove the 2025 smartwatch recovery [62] | Aktiia plans to license its cleared algorithm to third-party manufacturers [49]. Samsung and Apple are adding BP features [48][50] | Medical claims need clearance. Large makers often build in-house, so **partner first** | 18–36 months |
| **5** | **Health insurers** (German statutory and private funds, US payers) | F1/F3 for risk stratification of high-risk members (known aortic disease, hypertension) | Prevention and care-management budgets | The **GeDIG draft** would let German funds combine ePA and wearable data with explicit opt-in consent [59]. Bonus programmes already subsidise wearables [60] | The law is not yet passed. Solidarity and ethics concerns [60] | 24–36 months |
| **6** | **DiGA / digital-therapeutics makers** | The model embedded in a prescribable app (e.g. a post-CoA BP and hemodynamics coach) | DiGA reimbursement: average entry price about EUR 595 [58] | 1.9 M DiGA prescriptions and about EUR 400 M reimbursed so far [58] | Proof of benefit: fewer than 1 in 5 DiGA showed benefit at listing [58] | 24–36 months |
| **7** | **Hospital federated consortia and academic groups** | Access to the trained model in return for data and compute (Flower) | Grants, consortium fees | FLIP with Flower (2026) [37]. BC Platforms with Flower [38] | Data-processing agreements, governance | 3–12 months (little cash, high strategic value) |
| **8** | **Strategic acquirers** (Siemens Healthineers, Medtronic, HeartFlow, Materialise, wearable makers) | The trained model, the validation data and the team | M&A | CathWorks USD 585 M [23]. FEops [19]. Siemens Healthineers holds a wearable blood-flow modeling patent [54] | Traction and evidence | Exit path |

### 1.4 How each buyer pays (illustrative pricing, all [A])

| Buyer | Pricing model | Illustrative price [A] |
|---|---|---|
| Device maker | Programme licence plus validation package | EUR 80–200 k per programme per year |
| Pharma / CRO | Per study plus per enrolled patient | EUR 50–150 k per study + EUR 100–300 per patient |
| Clinic / telemonitoring centre | Per monitored patient per month (inside RPM-type reimbursement) | EUR 10–20 per patient per month |
| Wearable maker | Royalty per active user of the feature | EUR 0.5–2 per user per year |
| Insurer | Per high-risk member per year | EUR 5–15 per member per year |

### 1.5 Data and money flow

```mermaid
flowchart LR
    CT["CT or MRI once<br/>aortic geometry"] --> M["CardioFlow trained model<br/>physics-constrained surrogate<br/>with CFD cross-check"]
    W["Wearable stream<br/>HR, ECG, cuffless BP, PWV, activity"] --> M
    M --> O["Outputs with uncertainty<br/>gradient, WSS, central aortic pressure<br/>validation report"]
    O --> B1["Device makers<br/>post-market and in-silico"]
    O --> B2["Pharma and CROs<br/>digital endpoints"]
    O --> B3["Clinics and telemonitoring<br/>patient follow-up"]
    O --> B4["Insurers and DiGA<br/>risk programmes"]
    H["Hospital consortia<br/>Flower federated training"] -- "local training" --> M
    M -- "improved model" --> H
    B1 -- "licence fees" --> R["CardioFlow revenue"]
    B2 -- "study fees" --> R
    B3 -- "per-patient fees" --> R
```

### 1.6 Recommendation

1. **Sell first to device makers and pharma/CROs** (ranks 1–2). Offer the surrogate API plus a credibility package. These buyers have budgets now, and research or R&D use avoids the clearance bottleneck.
2. **Build the data side with Flower consortia** (rank 7) and **one cuffless-BP partner** (rank 4, for example a CE/FDA-cleared wrist device). This gives the model calibrated wearable data and outcome labels.
3. **Prepare the clinical product** (rank 3) for one narrow indication: **lifelong follow-up after CoA repair**. It has a clear unmet need (frequent hypertension, much of it masked) [55], a young, wearable-friendly population, and a measurable target (the pressure gradient).
4. **Treat insurers and DiGA as a phase-3 channel**, once the GeDIG law passes and benefit evidence exists [58][59].
5. **Run a freedom-to-operate check now** on Siemens Healthineers' US 10,971,271 B2 (blood-flow models personalised from wearable sensor networks, listed as active until about 2039) [54]. It is a risk, and it also marks Siemens Healthineers as a potential partner or buyer.

---

## 2. The clinical need

### 2.1 Burden

| Metric | Value | Source |
|---|---|---|
| Global CVD deaths, 2023 | 19.2 M (13.1 M in 1990) | [1] |
| EU CVD deaths, 2021 | about 1.7 M | [2] |
| EU economic cost of CVD, 2021 | EUR 282 bn in total (EUR 155 bn health and long-term care, 11 % of EU health spending) | [2] |
| Germany per-capita CVD cost | EUR 903, the highest in the EU | [2] |
| Global AAA prevalence (age 30–79), 2019 | 0.92 %, about 35 M people | [3] |
| Aortic-aneurysm deaths (age 55+) | 79.6 k (1990) to 138.5 k (2021); rupture mortality > 80 % | [4] |
| CoA birth prevalence (US surveillance, 2014–2018) | 5.8 per 10,000 live births | [6] |

### 2.2 Where hemodynamics changes decisions in aortic disease

| Indication | What the decision rests on today | What patient-specific hemodynamics adds | CardioFlow output |
|---|---|---|---|
| **Coarctation of the aorta** | Peak-to-peak gradient > 20 mmHg by catheter, a Doppler mean gradient > 20 mmHg, or an arm-to-leg blood-pressure difference > 20 mmHg [5]. Animal data suggest the 20 mmHg threshold, set decades ago, may be too high [7] | A gradient estimated without a catheter, plus "what-if" stent or repair scenarios | Pressure gradient (mmHg), velocity field |
| **Abdominal aortic aneurysm** | Maximum diameter, despite its known limits [9] | Low WSS (< 0.4 Pa) is associated with expansion and with rupture or reaching repair thresholds [8]. Lumen volume combined with WSS predicted 1-year growth [9] | WSS maps, regions of low WSS |
| **Thoracic aorta / aortic valve** | Imaging morphology. 4D-flow MRI where available | WSS and flow patterns. Different 4D-flow software packages show **no agreement on WSS** [17] | WSS, flow metrics, cross-modality check |

**What clinicians and researchers need:** an objective, reproducible hemodynamic number they can obtain without a catheter, delivered fast enough to fit into a care pathway or a study protocol.

---

## 3. Why patient-specific CFD has not scaled (pain points)

| # | Pain point | Evidence |
|---|---|---|
| P1 | **Labour and time.** Segmentation, geometry clean-up and meshing are manual and take hours to days per patient | [11]. In coronary CFD, one study reported about 6 h and USD 2,000 per case [10] |
| P2 | **Expertise gap.** Clinics lack automated segmentation and meshing tools, clinician-friendly outputs, IT integration and clinical engineers | [12] |
| P3 | **Variability and reproducibility.** The same images give different geometries, boundary conditions and WSS. The interquartile range of sac WSS was up to 56 % across 26 teams, and teams returned lumen geometries in different scales and coordinate frames | [13]. Segmentation alone shifted WSS by about 20 Pa [15] |
| P4 | **Unknown boundary conditions.** Patient-specific inflow and outflow data are often missing, so assumptions dominate | [15][16] |
| P5 | **Trust and credibility.** Physicians accept the results only to a limited extent because the assumptions vary so much | [16] |
| P6 | **Compute cost and latency.** Full 3D transient CFD is too slow for parameter sweeps or interactive use, which is why research is moving to AI surrogates | [27] |
| P7 | **Fragile toolchains.** Simulations fail or diverge (Courant number, bad boundary conditions) and need an expert to recover | `00_README_Data_Checklist_Today.pdf` (diverged-run demo) |

---

## 4. Customer segments and jobs-to-be-done

> This table covers buyers of the *simulation platform*. Buyers of the *trained model*, including the wearable use case, are covered in section 1.3.

| Segment | Who | Job to be done | Main pains | Willingness to pay | Regulatory path | Priority |
|---|---|---|---|---|---|---|
| **S1 Academic cardiovascular biomechanics labs** | University and hospital research groups (engineering and clinical). At least 26–45 active teams joined a single CFD challenge [13] | Run many reproducible patient simulations for papers and cohorts | P1, P2, P3, P6, P7 | Medium (grants, compute budgets) | Research use only, no CE mark needed | **Beachhead** |
| **S2 Medtech R&D and regulatory teams** | Makers of aortic stent grafts, TAVI and CoA stents | Virtual cohorts, worst-case analysis and credibility evidence for submissions | Building credibility evidence [29], speed, sweeps | High | Tool used inside the company's own design controls | **Beachhead** |
| **S3 Clinical users** | Paediatric and adult congenital cardiology (CoA), vascular surgery (AAA), cardiac radiology | Non-invasive gradient and WSS to support a treatment decision | P1, P2, P5 | High if reimbursed (HeartFlow precedent) | MDR Rule 11: at least Class IIa, possibly IIb [30] | Phase 3 |
| **S4 Federated research networks** | Hospital consortia and trusted research environments (e.g. FLIP built on Flower [37], BC Platforms with Flower [38]) | Train shared surrogate models without moving data | Data silos, GDPR | Medium (consortium funding) | GDPR, and EHDS from 2029 [34] | Channel / partner |
| **S5 Imaging platforms and marketplaces** | PACS and AI marketplaces (e.g. Sectra Amplifier, which already lists Nurea [24]) | Distribute validated tools | Integration effort | n/a (channel) | Matches the device class | Channel |
| S6 Pharma / CROs | In-silico trials in general | PK/PD-heavy work, weak fit for 3D flow | n/a | Low | n/a | Low |

---

## 5. Market sizing

### 5.1 Reference markets (third-party reports, use only as a direction)

| Market | Base | Forecast | Source |
|---|---|---|---|
| Digital twins in healthcare | USD 4.47 bn (2025) | USD 59.94 bn (2030), 68 % CAGR | [39] |
| Digital twins in healthcare (conservative estimate) | USD 1.57 bn (2025) | USD 4.69 bn (2030), 24 % CAGR | [40] |
| In-silico clinical trials | USD 3.81 bn (2025) | USD 7.25 bn (2032), 9.5 % CAGR | [41] |
| AI in cardiology | USD 1.69 bn (2025) | USD 14.83 bn (2033), 31 % CAGR | [42] |

**Caveat:** the 2030 digital-twin forecasts differ by a factor of **about 12.8**, and the 2025 base estimates for AI in cardiology differ by a factor of about 3 [40][42][43]. Treat these reports as signs of direction, not as numbers to plan on.

### 5.2 Proof that customers pay (comparable companies and deals)

| Signal | Facts | Why it matters for CardioFlow |
|---|---|---|
| HeartFlow (CFD-derived FFR from coronary CT) | FY2025 revenue USD 176.0 M, up 40 %. 1,465 US accounts. 2026 guidance USD 218–222 M [20] | Shows that a per-case CFD analytics business can scale |
| FFR-CT reimbursement | Category I CPT 75580 since 1 Jan 2024 [22]. US hospital outpatient payment (APC 5724) about USD 1,017 in 2025 [21] | Gives a price anchor of about USD 1,000 per case **once reimbursed** |
| Medtronic acquires CathWorks | Up to USD 585 M plus earn-outs. Completed 20 Apr 2026 [23] | Large companies are buying physiology-from-imaging technology |
| Materialise acquires FEops | July 2024. FE simulation for structural heart. TAVI simulation time cut from > 24 h to about 90 min [18][19] | Simulation-based planning is now consolidating into platforms |
| Synopsys acquires Ansys | Closed 17 Jul 2025 [44] | General simulation tools are consolidating toward the chip and electronics business, leaving the medical niche to specialists |

### 5.3 TAM / SAM / SOM for CardioFlow (illustrative, assumption-driven)

All values are annual EUR. Assumptions marked [A] still need validation (section 14). The arithmetic was checked in code.

| Layer | Logic | Inputs | Result |
|---|---|---|---|
| **A. Research tooling (S1)** | groups × spend | 600 groups worldwide [A] × EUR 25 k per year for tooling, compute and automation [A] | **EUR 15.0 M** |
| **B. Medtech in-silico flow evidence (S2)** | in-silico trial market × cardiology share × flow-simulation share | USD 3.81 bn [41] × 15 % [A] × 30 % [A] × 0.92 EUR/USD [A] | **EUR 157.7 M** |
| **C. Clinical aortic hemodynamics (S3, EU example)** | AAA repairs × price per case | about 60 k AAA repairs per year in Europe (older H2020 estimate) [25] × EUR 800 [A, below the US FFR-CT anchor of USD 1,017] | EUR 48.0 M at 100 % coverage, EUR 4.8 M at 10 % |
| **TAM** | A + B + C (full coverage) | | **≈ EUR 221 M** |
| **SAM (EU, without clinical certification)** | A × 35 % EU share [A] + B × 30 % EU share [A] | EUR 5.25 M + EUR 47.3 M | **≈ EUR 53 M** |
| **SOM (year 3, ARR)** | 25 research groups × EUR 15 k + 4 medtech contracts × EUR 120 k [A] | EUR 375 k + EUR 480 k | **≈ EUR 0.86 M (1.6 % of SAM)** |

**Sensitivity:** layer B dominates the result, so the two share assumptions (cardiology 15 %, flow-simulation 30 %) should be validated first. The clinical layer (C) only becomes real once there is CE marking plus reimbursement or a health-economic case.

---

## 6. Competitive landscape

### 6.1 Competitor matrix

| Player | Offering | Focus | Automation | Validation / regulatory status | Gap that CardioFlow addresses |
|---|---|---|---|---|---|
| **HeartFlow** | FFR-CT and Plaque Analysis service | Coronary | High (service) | FDA-cleared. CPT 75580 [20][22] | Coronary only. Closed service. No aortic WSS or gradients |
| **Medtronic / CathWorks FFRangio** | FFR from angiograms in the cath lab | Coronary | High | ALL-RISE trial: > 1,900 patients, 1-year MACE non-inferior to wire-based FFR [23] | Coronary only. Needs invasive angiography |
| **Materialise / FEops HEARTguide** | FE simulation of TAVI and LAAO device–anatomy interaction | Structural heart | Medium–high (service) | CE marked. Clinical studies report strategy changes in about 35 % of cases [18][19] | Device mechanics, not aortic flow hemodynamics |
| **Nurea PRAEVAorta 2** | AI aortic segmentation, diameters and volumes from CT | Aorta | High | CE (Class IIb) and FDA 510(k), Oct 2025 [24] | Morphology only: no flow, WSS or gradient. **Potential partner** for the geometry input |
| **Medtronic SmartPlan / PlanOp ERI** | EVAR sizing and endoleak risk index | AAA / EVAR | Service | ERI is CE marked for Endurant [25b] | Tied to one vendor's device |
| **Dassault Systèmes Living Heart / ENRICHMENT** | Virtual-twin platform and an in-silico trial playbook developed with the FDA | Heart / devices | Low–medium (expert) | 5-year FDA collaboration [28] | Enterprise cost. Expert-driven. Not built for patient throughput |
| **Synopsys (Ansys)** | General multiphysics CFD | Any | Low (expert) | Tool-level V&V | Needs a CFD engineer for every case |
| **Siemens Healthineers** | Patient and organ digital-twin vision, research | Heart | Research | n/a | No productised aortic CFD in the public material we found |
| **Open source**: OpenFOAM, SimVascular, Vascular Model Repository, **AortaCFD** | Free solvers, pipelines and data | Cardiovascular / any | Scripted (AortaCFD: one command) [14] | Research only | Still needs expertise to operate and recover. **CardioFlow builds on these** |
| **LLM CFD agents**: Foam-Agent, MetaOpenFOAM, OpenFOAMGPT | Natural-language-driven OpenFOAM automation | Generic CFD | High | Benchmark success 88.2 % (Foam-Agent) vs 55.5 % (MetaOpenFOAM) [26] | No physiological boundary conditions, no clinical validation layer, no cardiovascular domain knowledge |
| **AI surrogates**: NVIDIA PhysicsNeMo (Stanford MeshGraphNet 1D reduced-order model) | Building blocks for fast flow models | Cardiovascular examples | n/a | Research | Components rather than a workflow. **Potential partner** [27] |
| **4D-flow MRI post-processing** | Measured flow and WSS | Aorta / heart | Medium | Clinical CMR | MRI only. WSS is limited by resolution and inconsistent across software [17]. A substitute and a validation source |
| **Wearable-driven twins**: Duke LHMF (research) [53], Siemens Healthineers patent US 10,971,271 B2 [54] | Smartwatch-driven longitudinal hemodynamics. Blood-flow models personalised from wearable data | Coronary / systemic | Research / IP | npj Digit Med 2024. Granted US patent | Closest to F1. CardioFlow must differentiate (aortic focus, agentic pipeline, federated training) and clear freedom to operate |

### 6.2 Positioning map (qualitative judgement)

```mermaid
quadrantChart
    title Positioning by domain focus and automation level
    x-axis Generic CFD --> Cardiovascular specific
    y-axis Expert driven --> Autonomous
    quadrant-1 Automated CV analytics
    quadrant-2 Generic CFD agents
    quadrant-3 Expert CFD toolkits
    quadrant-4 CV research tools
    OpenFOAM: [0.10, 0.10]
    Ansys Fluent: [0.20, 0.25]
    MetaOpenFOAM: [0.15, 0.62]
    Foam-Agent: [0.22, 0.78]
    SimVascular: [0.70, 0.20]
    Living Heart: [0.62, 0.32]
    AortaCFD: [0.80, 0.45]
    FEops HEARTguide: [0.86, 0.60]
    Nurea PRAEVAorta: [0.78, 0.74]
    HeartFlow: [0.93, 0.70]
    CardioFlow Agent: [0.88, 0.90]
```

### 6.3 White space

The automated cardiovascular quadrant (top right) is **crowded for coronary arteries and structural heart** but **open for aortic hemodynamics**: gradients for CoA and WSS for AAA and the thoracic aorta. No player we found combines all four of:

1. agentic, natural-language orchestration of the whole pipeline,
2. high-fidelity physics (OpenFOAM) as the source of truth,
3. explicit physics validation with a credibility report,
4. a federated path to improve surrogates across hospitals.

---

## 7. Regulatory and adoption drivers (status 2 Dec 2026)

| Driver | Status | Implication for CardioFlow |
|---|---|---|
| **EU MDR Rule 11** | Software that informs diagnostic or therapeutic decisions is **at least Class IIa** and needs a notified body [30]. A Commission proposal of 16 Dec 2025 to revise Rule 11 is still in the legislative process [31] | Start as research-use-only. Build the QMS (ISO 13485) and IEC 62304 practices early. Plan for Class IIa/IIb when moving to clinical use |
| **EU AI Act** | The Digital Omnibus has been in force since 27 Jul 2026. High-risk duties for AI **embedded in regulated products such as medical devices** apply from **2 Aug 2028**, and for standalone high-risk AI from 2 Dec 2027 [32]. AI-enabled medical devices remain high-risk alongside the MDR [33] | Two years to design in data governance, logging, human oversight and robustness. The agent's audit trail and validation report directly serve these duties |
| **EHDS** | In force since 26 Mar 2025. Most secondary-use rules (including training and testing AI in medical devices) apply from **Mar 2029** [34][35] | A regulated route to multi-centre data from 2029. Federated learning works before and after that date |
| **GDPR / data silos** | Hospitals rarely centralise imaging data. Federated learning improves models without sharing data [36] | **Flower** is the differentiator. It is already used in NHS-linked infrastructure (FLIP, Feb 2026) [37] |
| **FDA guidance on modeling credibility** | Final Nov 2023. A risk-informed credibility framework for **physics-based** models, aligned with ASME V&V 40 [29] | CardioFlow's validation layer (conservation, convergence, ranges, surrogate vs CFD) maps onto credibility evidence that S2 customers need |
| **In-silico trials playbook** | Dassault and FDA ENRICHMENT project completed, playbook published [28] | Validates the in-silico evidence market (S2) |
| **Reimbursement precedent** | FFR-CT moved to a Category I CPT code in 2024 [22] | Shows the route for imaging-derived hemodynamics. We found no aortic equivalent yet, which is both an opportunity and a risk |
| **FDA guidance on digital health technologies** | Final Dec 2023. Covers wearables used for remote data acquisition in trials [61] | Opens the pharma/CRO buyer for wearable-derived endpoints |
| **US remote patient monitoring** | The 2026 code set adds a 2–15-day device code (99445) and a 10–19-minute management code [56] | A reimbursable vehicle for clinic-side F1 in the US |
| **Germany: telemonitoring, DiGA, GeDIG** | Heart-failure telemonitoring has been in the EBM since 2022, with the full care chain since mid-2025, but uptake is low [57]. DiGA average entry price about EUR 595 [58]. GeDIG draft: insurers could use wearable and ePA data with opt-in consent [59] | No German route for aortic telemonitoring today, so start with research and pharma. Watch GeDIG |

---

## 8. Unmet needs mapped to CardioFlow features

| ID | Unmet need | Evidence | CardioFlow capability | Hackathon proof point (proposal §11) |
|---|---|---|---|---|
| N1 | Get hemodynamics without expert labour (hours or days per case) | P1, P2 [11][12] | Natural-language request → plan → AortaCFD/OpenFOAM pipeline run by the agent | Criteria 1–4 |
| N2 | Reproducible, comparable results across sites | P3 [13][15] | Versioned templates, logged parameters, a deterministic case set-up, and provenance in the report | Criterion 2 (plan) + report |
| N3 | Results that can be trusted and audited | P5 [16], FDA credibility guidance [29] | Validation layer (mass conservation, residuals, plausible ranges) plus a confidence and validation summary | Criteria 5, 7 |
| N4 | Recover automatically from failed or diverged runs | P7 | The agent monitors convergence, detects divergence (Courant number, boundary conditions) and repairs and re-runs | Criterion 5 (diverged-log demo) |
| N5 | Clinically meaningful outputs | §2.2 [5][8] | Pressure gradient in mmHg (CoA), WSS maps in Pa (AAA), velocity | Criterion 6 |
| N6 | Fast what-if analysis and parameter sweeps | P6 [27] | PINN, FNO or AortaCFD-X surrogates. The agent chooses the level of fidelity and cross-checks against CFD | AI layer (optional) |
| N7 | Use multi-centre data without moving it | GDPR, EHDS [34][36] | Flower federated training of surrogates | Roadmap |
| N8 | Outputs that clinicians can read | P2 [12] | Automatically generated scientific and clinical summary with plots | Criterion 8 |

---

## 9. Value proposition by segment

- **S1 Research labs:** cut the time to a validated simulation from days to hours or less. Get the same result for the same input. Batch whole cohorts.
- **S2 Medtech:** virtual patient cohorts and sweeps on demand, with a credibility package structured along the lines of ASME V&V 40 and the FDA guidance.
- **S3 Clinicians (later):** a non-invasive gradient and WSS report alongside the CT, with a clear statement of validation and uncertainty.
- **What not to claim today:** diagnostic accuracy, clinical benefit or regulatory clearance. CardioFlow is a research-use-only prototype.

---

## 10. Business model options

| Model | Customer | Pricing logic | Pros | Cons |
|---|---|---|---|---|
| Open core + hosted agent (SaaS) | S1 | Seat or lab licence plus compute credits | Builds on the open-source community (AortaCFD, OpenFOAM) | OpenFOAM is GPL, so architecture and distribution need checking |
| On-premises enterprise | S2, hospitals | Annual licence | Data never leaves the site | Heavier sales cycle |
| Evidence-package services | S2 | Per project (credibility dossier, virtual cohort) | High value per deal, early revenue | Service-heavy |
| Per-case clinical analysis | S3 | About EUR 500–1,000 per case [A], anchored on FFR-CT | Scales like HeartFlow | Needs CE / FDA clearance and reimbursement |
| Federated surrogate network | S4 | Consortium membership | Network effects, a moat | Slow to build |

---

## 11. Go-to-market phases

```mermaid
flowchart LR
    P1["Phase 1: 0-12 months<br/>Research-use-only agent<br/>Academic labs and medtech pilots"] --> P2["Phase 2: 12-30 months<br/>Credibility evidence packages<br/>FDA modeling guidance and ASME V&V 40"]
    P2 --> P3["Phase 3: 30+ months<br/>Regulated decision support<br/>CoA gradient and AAA WSS, MDR IIa-IIb"]
    F["Federated surrogate network<br/>Flower across hospitals"] -.-> P2
    F -.-> P3
    V["Retrospective validation<br/>cath gradients and AAA growth cohorts"] -.-> P3
```

**EU / Germany focus:** Germany is the largest TAVI market in Europe [45]. Its heart-surgery registry recorded 24,957 transcatheter valve interventions in 2024 [46]. Germany also has the highest per-capita CVD cost in the EU [2], and it is home to Flower Labs (Hamburg) [47]. Start with German and EU university hospitals and aortic-device makers.

---

## 12. Risks and mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Regulatory burden (MDR Class IIa+, AI Act from Aug 2028) | Slows the clinical phase | Research use first. Start QMS and IEC 62304 early. Keep the LLM as orchestrator and the physics solver as the numerical decision path |
| Clinical evidence gap | No adoption by clinicians | Retrospective validation against catheter gradients (CoA) and AAA growth cohorts. Co-author with clinical partners |
| LLM errors or hallucination | Wrong set-up, loss of trust | Deterministic templates, validation gates, human review, full audit log |
| Missing patient boundary-condition data | Uncertain results [15] | Physiological defaults, surrogate-driven sensitivity sweeps, uncertainty shown in the report |
| No aortic reimbursement code | Weak clinical business case | Sell to S1 and S2 first. Build health-economic evidence |
| Incumbents expand (HeartFlow beyond coronary, Nurea adds flow, Materialise) | Window closes | Move fast, stay open, use federated network effects. Partner with morphology tools rather than compete |
| Compute cost and latency | Poor user experience and margins | GPU acceleration, surrogates, coarse meshes for triage |
| Weak market-report figures | Mis-sizing | Bottom-up validation through interviews (section 14) |
| **IP: Siemens Healthineers US 10,971,271 B2** (blood-flow modeling personalised from wearable data, listed active until about 2039) [54] | Could restrict the F1 wearable twin in the US | Freedom-to-operate analysis, design-around, or a licence or partnership |
| Wearable signal quality (cuffless BP not endorsed for clinical decisions [51]) | Garbage in, garbage out | Calibrated devices only, uncertainty propagation, a periodic cuff anchor, validation against invasive data |
| Insurer use of wearable data seen as eroding solidarity [60] | Reputation, adoption | Opt-in, patient-controlled use cases for care management, not for setting premiums |

---

## 13. Why now

- LLM agents can now automate most OpenFOAM tasks end to end [26]. Open aortic pipelines exist [14].
- GPU-based physics-ML surrogates are mature enough to work with cardiovascular geometries [27].
- The rules are clearer: final FDA guidance on simulation credibility [29], fixed AI Act dates [32] and the EHDS timeline [34].
- The market has validated CFD-derived analytics through HeartFlow's IPO and growth [20], the CathWorks deal [23] and Materialise–FEops [19].
- Federated infrastructure is entering healthcare production (FLIP with Flower, 2026) [37].
- Wearables now have regulator-cleared cardiovascular functions: Apple hypertension notifications (FDA, Sep 2025) [48], Aktiia OTC cuffless BP (FDA, Jul 2025) [49], and Samsung BP in the US since Mar 2026 [50].
- Wearable-driven 3D hemodynamic twins have been demonstrated over millions of heartbeats [53].
- From 2026, US RPM codes can be billed with only 2–15 days of data [56].

---

## 14. Validation plan and open questions

**Interviews (10–15):** 5 academic cardiovascular biomechanics groups, 4 medtech R&D and regulatory leads (aortic stent grafts, TAVI), 3 clinicians (paediatric cardiology for CoA, vascular surgery for AAA, radiology), and 2 federated-network operators.

| Hypothesis | Test | Stop / pivot signal |
|---|---|---|
| H1: Labs spend more than 1 person-day per patient model | Time-tracking questions | < 2 h already, so automation adds little value |
| H2: Labs would pay at least EUR 15 k per year | Willingness-to-pay ladder | < EUR 5 k, so pursue a grant or open-source model |
| H3: Medtech needs simulation-credibility evidence for aortic devices | Regulatory-lead interviews | They already have this in-house with Ansys |
| H4: Clinicians would act on a non-invasive CoA gradient or an AAA WSS map | Case-vignette test | Diameter and Doppler judged sufficient |
| H5: Hospitals would join a federated surrogate network | Data-governance interviews | Legal blockers even with federated learning |
| H6: Device makers would pay for wearable-based post-market hemodynamic follow-up | Interviews with post-market and clinical-affairs leads | Imaging follow-up judged sufficient |
| H7: A cuffless-BP vendor would partner (data and distribution) | Business-development talks | Exclusive in-house roadmaps |
| H8: Sponsors accept model-derived wearable hemodynamics as an exploratory endpoint | Sponsor and CRO interviews | Endpoint rejected without invasive validation |

**Open questions:** the real number of active cardiovascular CFD groups. Medtech budgets for modeling and simulation. Whether the 2025 MDR Rule 11 proposal lowers the class. Clinical appetite for a WSS biomarker.

---

## 15. Pitch snippets (hackathon)

- *"Each year cardiovascular disease kills 19 million people and costs the EU EUR 282 billion. Aortic decisions still rest on a ruler and a catheter."*
- *"Patient-specific CFD can give clinicians the pressure gradient and wall shear stress, but each case takes an expert days, and different teams get answers up to 56 % apart."*
- *"CardioFlow Agent makes this a single request: physics as the source of truth, a validation report on every result, and Flower so hospitals can improve the models without sharing patient data."*
- *"A smartwatch sees your pulse and a CT sees your aorta. CardioFlow's trained model connects the two into a living aortic twin that device makers and pharma can license today."*

---

## Sources

1. ACC / GBD 2023 special report press release (Sep 2025): https://www.acc.org/About-ACC/Press-Releases/2025/09/23/19/19/Report-Cardiovascular-Diseases-Caused-1-in-3-Global-Deaths-in-2023
2. ESC press release, EU cost of CVD (Luengo-Fernandez et al., Eur Heart J 2023): https://www.escardio.org/The-ESC/Press-Office/Press-releases/Price-tag-on-cardiovascular-disease-in-Europe-higher-than-entire-EU-budget, and https://pmc.ncbi.nlm.nih.gov/articles/PMC10691195
3. Song et al., Global prevalence of AAA, Ann Surg 2023: https://pmc.ncbi.nlm.nih.gov/articles/PMC10174099/
4. Ma et al., Global burden of aortic aneurysm in adults over 55, Front Cardiovasc Med 2025: https://www.frontiersin.org/articles/10.3389/fcvm.2025.1629635/full
5. ACC/AHA adult congenital heart disease guideline, CoA intervention criteria (table): https://pmc.ncbi.nlm.nih.gov/articles/PMC9876736/table/T37
6. Stallings et al., CCHD prevalence 2014–2018 (CoA 5.8 per 10k): https://pmc.ncbi.nlm.nih.gov/articles/PMC8915134/table/T2
7. medRxiv, CoA gradient threshold in a rabbit model: https://medrxiv.org/content/10.1101/2023.10.30.23297766v2.full.pdf
8. Low shear stress and AAA expansion and events (Oxford): https://www.ndorms.ox.ac.uk/publications/1504560
9. Volumetric and WSS analysis for AAA progression, Radiology 2020: https://pubmed.ncbi.nlm.nih.gov/32228297/
10. Review of coronary and intracardiac CFD (6 h / USD 2,000 per case): https://pmc.ncbi.nlm.nih.gov/articles/PMC6028770
11. AI-powered model construction for aortic CFD (arXiv 2503.12515): https://arxiv.org/pdf/2503.12515
12. Barriers to clinical CFD (Arq Bras Cardiol): https://scielo.br/j/abc/a/nmrT7V8pVXCQkzmTwrRVpyP/?lang=en
13. Valen-Sendstad et al., 2015 International Aneurysm CFD Challenge: https://pmc.ncbi.nlm.nih.gov/articles/PMC6290689
14. AortaCFD project site: https://jiewangnk.github.io/AortaCFD-web/
15. Segmentation and outlet-BC variability in intracranial aneurysms: https://pmc.ncbi.nlm.nih.gov/articles/PMC10602961
16. MATCH Phase Ib (physician acceptance, boundary-condition assumptions): https://pmc.ncbi.nlm.nih.gov/articles/PMC6524809
17. Trauzeddel et al., 4D-flow post-processing software comparison, Front Cardiovasc Med 2024: https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11467864/
18. Materialise, FEops TAVR evidence: https://www.materialise.com/fr/medical/pds/cardiovasculaire/transcatheter-aortic-valve-replacement, and https://www.materialise.com/de/inspiration/artikel/automation-accelerates-structural-heart-planning
19. Materialise press release, FEops acquisition (Jul 2024): https://www.materialise.com/en/news/press-releases/expanding-cardiovascular-capabilities-feops-acquisition
20. HeartFlow Q4 / FY2025 results (Mar 2026): https://ir.heartflow.com/news-releases/news-release-details/heartflow-reports-fourth-quarter-and-full-year-2025-financial
21. HeartFlow reimbursement page (CY2025 APC rates): https://www.heartflow.com/?p=1466
22. HeartFlow, FFR-CT Category I CPT transition: https://www.heartflow.com/wp-content/uploads/2025/02/cat-i-transition-for-hcps.pdf
23. Medtronic completes CathWorks acquisition (Apr 2026): https://news.medtronic.com/2026-04-20-Medtronic-completes-acquisition-of-CathWorks,-expanding-its-leadership-in-transforming-care-for-patients-with-cardiovascular-disease
24. Nurea PRAEVAorta 2 FDA clearance (Oct 2025): https://evtoday.com/news/nureas-praevaorta-2-software-cleared-by-fda-for-aortic-aneurysm-management, and Sectra Amplifier listing: https://amplifiermarketplace.sectra.com/vendor/nurea/
25. CORDIS, VASCOPS H2020 project (about 60 k aneurysm repairs per year in Europe): https://cordis.europa.eu/project/id/663424/fr
25b. Medtronic SmartPlan / PlanOp ERI: https://www.medtronic.com/en-ie/l/e/emea/cardiovascular/aortic-plus/smartplan.html
26. Yue et al., Foam-Agent (arXiv 2509.18178): https://arxiv.org/html/2509.18178v1
27. NVIDIA, AI surrogates for patient-specific cardiovascular care (PhysicsNeMo, Stanford): https://developer.nvidia.com/blog/enabling-greater-patient-specific-cardiovascular-care-with-ai-surrogates/
28. Dassault Systèmes, ENRICHMENT playbook with FDA: https://www.3ds.com/newsroom/press-releases/dassault-systemes-collaboration-yields-breakthrough-guide-using-virtual-twins-clinical-trials
29. FDA guidance, Assessing the Credibility of CM&S in Medical Device Submissions (Nov 2023): https://www.fda.gov/regulatory-information/search-fda-guidance-documents/assessing-credibility-computational-modeling-and-simulation-medical-device-submissions, and https://www.imagwiki.nibib.nih.gov/node/538691
30. MDR Rule 11 / MDCG 2019-11 overview: https://casrai.org/guides/mdcg-2019-11
31. Baker McKenzie, Commission MDR/IVDR simplification proposal (16 Dec 2025): https://healthcarelifesciences.bakermckenzie.com/2025/12/19/the-eus-2025-proposal-to-simplify-the-medical-and-in-vitro-diagnostic-devices-regulations-mdr-ivdr/, and Gleiss Lutz: https://www.gleisslutz.com/en/know-how/radical-simplification-mdr-and-ivdr-and-broad-inapplicability-ai-act-medical-devices-and-ivds
32. CMS, EU Digital Omnibus now in force (high-risk dates): https://cms.law/en/gbr/publication/the-eu-s-digital-omnibus-streamlined-ai-act-compliance-rules-are-now-in-force
33. Taylor Wessing, AI-enabled medical devices confirmed as high-risk: https://www.taylorwessing.com/en/international-life-sciences-newsletter/life-sciences-legal-lens-vol-2/update-ai-enabled-medical-devices-and-ivds-confirmed-as-high-risk
34. European Commission, EHDS Regulation: https://health.ec.europa.eu/ehealth-digital-health-and-care/european-health-data-space-regulation-ehds_en, and Inside Privacy: https://www.insideprivacy.com/uncategorized/european-health-data-space-published/
35. Sidley, EHDS secondary use (incl. AI training in medical devices): https://goodlifesci.sidley.com/2025/09/23/navigating-the-european-health-data-space-regulation-what-life-sciences-companies-need-to-know-about-secondary-use-implementation-now-a-tracking-tool-september-2025/
36. Sarma et al., Federated learning improves site performance without data sharing (JAMIA 2021): https://pmc.ncbi.nlm.nih.gov/articles/PMC8200268
37. King's College London, FLIP launch with deepc and Flower Labs (Feb 2026): https://www.kcl.ac.uk/news/securing-patient-data-in-large-scale-ai-healthcare-development-ai-centre-and-deepc-launch-flip
38. BC Platforms partners with Flower Labs: https://www.bcplatforms.com/?p=11205
39. MarketsandMarkets, Digital Twins in Healthcare: https://www.marketsandmarkets.com/Market-Reports/digital-twins-in-healthcare-market-74014375.html
40. Next Move Strategy Consulting, Digital Twins in Healthcare: https://nextmsc.com/index.php/report/digital-twins-in-healthcare-market
41. ResearchAndMarkets, In Silico Clinical Trials 2025–2032: https://www.businesswire.com/news/home/20251219565272/en/In-Silico-Clinical-Trials-Market-Analysis-and-Forecast-2025-2032-Strategic-Partnerships-and-Technological-Convergence-Propel-Growth---ResearchAndMarkets.com
42. Grand View Research, AI in Cardiology (via ResearchAndMarkets): https://www.researchandmarkets.com/report/artificial-intelligence-in-cardiology
43. TechSci Research, AI in Cardiology (low estimate), and Towards Healthcare (high estimate): https://www.techsciresearch.com/report/artificial-intelligence-in-cardiology-market/23989.html, and https://towardshealthcare.com/insights/ai-in-cardiology-market-size
44. Synopsys completes Ansys acquisition (Jul 2025): https://news.synopsys.com/2025-07-17-Synopsys-Completes-Acquisition-of-Ansys
45. Deutsches Ärzteblatt International 2/2026, TAVI in Germany: https://di.aerzteblatt.de/int/archive/article/248081
46. DGTHG German Heart Surgery Report 2024: https://dgthg.de/inhalt/uploads/2026/02/German-Heart-Surgery-Report-2024.pdf
47. Flower Labs (Hamburg), Series A coverage: https://fortune.com/2024/02/15/flower-labs-federated-learning-pioneer-valued-at-100-million-in-venture-capital-funding-round/, and https://dealroom.co/companies/flower-labs/
48. Apple Watch Hypertension Notifications: FDA 510(k) K250507 summary: https://fda.innolitics.com/device/K250507, and Apple validation paper (Sep 2025): https://www.apple.com/sg/health/pdf/Hypertension_Notifications_Validation_Paper_September_2025.pdf
49. Aktiia / Hilo FDA OTC clearance (Jul 2025): https://hlth.com/insights/news/aktiia-gets-fda-clearance-for-otc-cuffless-blood-pressure-monitor-2025-07-08, https://www.mobihealthnews.com/news/aktiia-gets-fda-clearance-otc-cuffless-blood-pressure-monitor-0, and https://www.fiercebiotech.com/medtech/fda-clears-over-counter-cuffless-blood-pressure-monitor-hilo-bracelet
50. Samsung BP monitoring in the US (Mar 2026): https://samsungmobilepress.com/articles/samsung-health-blood-pressure-monitoring-us-galaxy-watch, and wellness classification: https://www.androidauthority.com/p-3653403
51. ESC scientific statement on cuffless BP devices (2026): https://research.utwente.nl/en/publications/cuffless-blood-pressure-monitoring-devices-technical-foundations-/, and ESH validation recommendations (2023): https://pubmed.ncbi.nlm.nih.gov/37303198/
52. Smartwatch cfPWV accuracy (Front Cardiovasc Med 2022): https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9353553/, and wearable PWV method comparison (JMIR preprint): https://preprints.jmir.org/preprint/105746
53. Tanade et al., Longitudinal hemodynamic mapping for wearable-driven coronary digital twins, npj Digit Med 2024: https://scholars.duke.edu/publication/1645061, and Duke news: https://pratt.duke.edu/news/measuring-long-term-heart-stress-dynamics-with-smartwatch-data/
54. Siemens Healthineers, US 10,971,271 B2 (US 2017/0293735 A1), Personalized Blood Flow Modeling Based on Wearable Sensor Networks (legal status per Google Patents, not a legal opinion): https://patents.google.com/patent/US20170293735A1/en
55. Hypertension after CoA repair, systematic review: https://pmc.ncbi.nlm.nih.gov/articles/PMC8905104, and masked hypertension in children after repair (Cardiol Young): https://cambridge.org/core/journals/cardiology-in-the-young/article/is-the-burden-of-late-hypertension-and-cardiovascular-target-organ-damage-in-children-and-adolescents-with-coarctation-of-the-aorta-after-early-successful-repair-different-to-healthy-controls/8CA1BAAA2400D1FC97A60D3A5FAAD46E
56. US RPM 2026 codes and rates: https://www.healthrecoverysolutions.com/blog/2026-rpm-and-ccm-reimbursement-codes-and-payment-updates, and https://cgm.com/usa_en/articles/articles/2026-medicare-rpm-code-changes-what-your-practice-is-leaving-on-the-table.html
57. Heart-failure telemonitoring in Germany: KBV https://www.kbv.de/praxis/digitalisierung/anwendungen/telemonitoring-herzinsuffizienz, and 2025 uptake (statement in the Bundestag lobby register, Nov 2026): https://www.lobbyregister.bundestag.de/media/7c/0f/870069/Stellungnahme-Gutachten-SG2611060025.pdf
58. DiGA: GKV-Spitzenverband DiGA report 2025: https://www.gkv-spitzenverband.de/media/dokumente/krankenversicherung_1/telematik/digitales/2025_DiGA_Bericht_GKV_SV.pdf, Ärzteblatt (AOK, average entry price): https://www.aerzteblatt.de/news/ruf-nach-neuen-regeln-fur-finanzierung-digitaler-gesundheitsanwendungen-f9098642-291e-4a4e-a5b3-9d3304e31d44, and GTAI: https://www.gtai.de/en/invest/service/publications/markets-germany/digital-doctoring-2009806
59. GeDIG draft (vendor summary; check against the official text): https://www.thryve.health/blog/germanys-gedig-act-digital-health-innovation
60. Insurer bonus programmes and wearables: https://www.ifa-berlin.com/news/data_get-paid-to-stay-healthy_032026, and Bredthauer et al., ethics of behaviour-based insurance models (2025): https://portal.fis.tum.de/en/publications/the-ethics-of-behaviour-based-insurance-models-solidarity-based-c/
61. FDA guidance, Digital Health Technologies for Remote Data Acquisition in Clinical Investigations (Dec 2023): https://fda.gov/media/155022/download
62. Counterpoint Research, global smartwatch shipments 2025: https://counterpointresearch.com/cn/insights/Global-Smartwatch-Shipments-Swing-to-Growth-in-2025-Led-by-China, and summary of health features as a growth driver: https://the5krunner.com/2026/02/27/smartwatch-market-growth-2025/
