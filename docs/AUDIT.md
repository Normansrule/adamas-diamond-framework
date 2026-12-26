# ADAMAS expert audit (Phase 0)

**Status: findings only. Nothing in the code or chapters has been changed. Fixes wait for review at the Phase 0 gate.**
Audited: branch `claude/v0.26.0` (v0.24 on `main` plus the unreleased v0.25 and v0.26), October 2026.

## How the audit was done

Five reviewer roles each checked every claim in their area for four things: physics (equations, units, validity limits), agreement with the cited source (re-read), practicality (machines, cost, yield), and internal consistency across the README, chapters, code and paper.

| Panel | Roles | Scope | IDs |
|---|---|---|---|
| Materials and devices | Chemical vapor deposition (CVD) grower; wide-bandgap device physicist | Chapters 01–05, 12, 13, E9; `materials`, `doping`, `power`, `converter`, `thermal`, `wafer`, `logic` | G1–G24 |
| Quantum optics | Nitrogen-vacancy (NV) experimentalist | Chapters 06–08, E5, experiments; `nv`, `photophysics`, `gate_budget`, `coupling`, `register`, `action` | Q1–Q27 |
| Error correction, fab, consistency | Error-correction theorist; fab process engineer; consistency checker | Chapters 09–11, E1, E2, E6, E10, E11, traveler, validation, paper; `qec`, `circuit_qec`, `xzzx_native`, `resource`, `scaling`, `traveler` | E1–E29 |
| Software | Code review of the unreleased v0.26 | Equations in Action, desktop app, service worker, `adamas app` | S1–S15 |

**Lead re-check.** Every critical finding was re-checked by hand: the code was rerun, or the primary source was re-read. Those rows are marked ✔. Sources were re-read from arXiv and publisher pages. Crossref, doi.org and PubMed Central were blocked in this environment. Rows that rely on memory or a summary page say so in the evidence. Labels follow the rigor rules: **demonstrated** (peer-reviewed), **reported** (industry, preprint or press release), **proposed here** (this repository's model or idea).

**Totals.** 80 findings: 8 critical, 33 major, 31 minor, and 8 checked correct. A further 15 code findings in the unreleased v0.26 are listed separately.

---

## 1. What changes the headline story

These eight critical findings change numbers that appear in the README key findings, the preprint abstract, or the build plan. Fixing them will regenerate those numbers. The v0.25 "what to measure next" analysis must be rerun after G6/G7 and E9, because it was computed on the flawed models.

| # | Claim today | What the audit found | Effect after the fix |
|---|---|---|---|
| **G6, G7** ✔ | "Diamond's EV-inverter (electric vehicle) loss advantage over silicon carbide (SiC) is a median 3.8×" | The model assumes every boron acceptor in the drift layer is ionized. At the 1.31×10¹⁷ cm⁻³ a 1200 V drift needs, the package's own solver gives **0.50 % ionized at 300 K** (21.7 % at 573 K). Resistance ∝ 1/f_ion and loss ∝ √R, so the ratio falls by about 14×. The temperature factor is also normalized to 300 K instead of to full ionization. | A bulk-doped diamond switch **loses to SiC by about 4× at 300 K** (ratio ≈ 0.27). It wins only when hot (150–300 °C junction) with good mobility, where it roughly matches ideal gallium nitride (GaN). Lateral hole-gas devices (Saha) avoid ionization and need their own model. |
| **G4** | All wafer-scale power claims use a 10 MV/cm critical field | The 10 MV/cm figure is theoretical. Small-area homoepitaxial diamond reaches about 7.7 MV/cm. Wafer-scale heteroepitaxial diamond (about 10⁷ dislocations per cm²) measures **1–2 MV/cm**, with leakage at threading dislocations [kwak2021, weippert2022, saha2021]. | The critical field, and so the Baliga figure of merit (BFOM), must depend on dislocation density. On today's heteroepitaxial wafers BFOM is about 10² × silicon, not 49,000×. |
| **G1** | "Reproducible 3-inch single-crystal diamond was reported in 2026" | The only source is a Semiconductor Today news item [e6orbray2026], with no substrate, dislocation density, X-ray rocking curve, yield or price. Peer-reviewed record: one 92 mm plate (2017) [schreck2017], and 2-inch wafers at about 2×10⁷ cm⁻² [kim2021, qu2024]. | Relabel as an industry claim, keep the source, and drop it as support for cost or quality. |
| **E1** ✔ | RSA-2048 at 1 ms readout: "about a year" (README E10 row, E10.2) versus "6.0 years" (key findings, E10.5, paper) | Two different models, each arithmetically right (section 2). | One statement naming both models. |
| **E22** | Traveler step S08: hydrogen plasma at 600–800 °C, after the NV centers are created | Hydrogen plasma at 700–1000 °C passivates NV centers into non-luminescent NVH deep into the crystal, and annealing does not restore them [stacey2012] (only the arXiv version was read). The qubit variant of the flow would erase its own qubits. | Hard-mask the qubit windows during S08, or move hydrogen termination before implantation, or use low-temperature atomic hydrogen. Add an automated thermal-budget rule. |
| **Q1** ✔ | "The measured 0.67 means the NV⁻ charge state was ready only 0.75 of the time: preparation, not coherence, is the bottleneck" | Dolde 2013's supplement says the tomography was "normalize[d] … to a charge state preselected scheme" and that "a NV initialization close to unity is assumed" (re-read, arXiv 1212.2804). Charge state was normalized out, so it cannot explain the 0.67. Dolde 2014 names coherence time and imperfect initialization. | Withdraw the headline. The validation row becomes a known discrepancy (18/19 → 17/19). The two-qubit gate budget needs a real error model (Q2, Q3). |
| **Q4** | "Qubits must sit within about 15 to 30 nm" (README §5, chapters 7, 8) | A diffraction-limited spot is about 250 nm, so both NVs sit in one spot. Every room-temperature pair so far was addressed **spectrally** (different crystal orientations, lines about 30 MHz apart) and read out jointly. Chapter 7 even recommends aligning all NVs, which removes that route (Q5). | Add the addressing problem and the solution table (section 2) to §5, chapter 7 and chapter 8. |

The reviewers also flag two major findings that weaken v0.24–v0.25 results:
- **E9:** the XZZX threshold of 1.59 % and the 67 M-qubit machine assume bias-preserving CNOT gates, which two-level spins cannot have. The robust XZZX advantage is idle and readout dephasing.
- **E5:** the machine's die area assumes a 1 µm cell pitch while its gates assume 25 nm, so no link between cells is defined.

---

## 2. The three known issues, resolved

### 2a. RSA-2048 runtime (E1, E2, E4) ✔

| Model | Where | Assumptions | Result at 1 ms |
|---|---|---|---|
| Scaled 2021 layout (`adamas.scaling`) | README:473, E10.2 | Gidney and Ekerå's published 8 h (20 M qubits, distance 27, 10⁻³ gate error, 1 µs cycle, 10 µs reaction time) scaled linearly by cycle time; assumes the reaction time scales too | **≈ 0.9 years** |
| Circuit-level (`adamas.resource`) | Key findings, E10.5, paper | 6,000 logical qubits; 3×10⁹ logical steps run in series at d rounds each; Λ = 3.56 fitted at d ≤ 7 with a 0.3 % link error (not demonstrated); 1,105 µs round | **6.0 years**, distance 57, 78 M qubits |
| Circuit-level, calibrated so it reproduces the published 8 h at the published parameters | proposed | Effective step count about 1.07×10⁹ instead of 3×10⁹ | **≈ 2.1 years**, distance 55, 73 M qubits |

The 6.57× gap between the first two rows comes from three factors: distance (2.11×), round length (1.105×), and the serial schedule (2.81×). The 3×10⁹ figure is a Toffoli-gate count used as a serial step count. At the paper's own parameters, that overstates the published runtime 3.2×.

**Proposed single statement:** "At 1 ms NV readout an RSA-2048 job takes roughly 1 to 6 years: about 1 year by scaling the published 2021 estimate to the slower cycle, and 6 years from this repository's circuit-level model (about 2 years when calibrated to the published schedule). Area and power are not the limits; readout speed and link fidelity are." Also state the uncertainty as a median of 3.6 years (P10–P90: 1.2–15.5 years) instead of hanging the range on the 6.0-year baseline (E19).

### 2b. Wafers: industry claim versus peer-reviewed, and what dislocations do (G1–G5)

| Material class | Largest | Dislocation density (cm⁻²) | Measured breakdown | NV coherence | Label |
|---|---|---|---|---|---|
| High-pressure high-temperature (HPHT) plate | about 10 mm (10 × 10 mm² (111) plate [stoupin2016], added in v0.28) | about 10¹–10³ | — | Low-strain plates: T₂* ≈ 1.3 µs (strain plus charge, ensemble) [blinder2024] | demonstrated |
| CVD on HPHT (homoepitaxial) | about 10 mm; mosaics larger, with tile boundaries | about 10²–10⁵ [sumiya2012, friel2009] | ≥ 7.7 MV/cm, small area [volpe2010] | T₂ up to 1.8–2.4 ms in ¹²C-enriched layers [balasubramanian2009, herbschleb2019] | demonstrated |
| Heteroepitaxial on Ir/YSZ/Si or sapphire | 92 mm one-off plate [schreck2017]; 2-inch wafers [kim2021, qu2024] | ≈ 2×10⁷ at the growth surface; above 10¹⁰ right after nucleation, 2–10×10⁷ at 1–2 mm thickness [stehl2013] (corrected in v0.27) | 1.1–2 MV/cm [kwak2021, weippert2022, saha2021] | Single NV T₂ = 5 µs [nelz2019]; T₂ 98–539 µs over laterally overgrown regions [oshnik2025, preprint] | demonstrated / reported |
| "Reproducible 3-inch", 2026 | 76 mm | not reported | not reported | not reported | **reported (industry)** |

**Proposed models.** All fitted forms are labeled proposed here.
- *Breakdown:* E_BR ≈ 7.7 − 2.1·log₁₀(D/10⁴) MV/cm for 10⁴ ≤ D ≤ 10⁷ cm⁻². This is a fit to the points above. Add a killer-defect survival factor exp(−A·f_k·D), where f_k, the fraction of dislocations that kill a device, is a measured unknown.
- *Coherence:* static strain ε ≈ b/(2πr) at mean dislocation distance r = 1/(2√D), with Burgers vector b = 0.252 nm and spin-strain coupling ≈ 10.9 GHz per unit strain [marshall2022]. Ensemble T₂* ≈ 1.2 µs at D = 10⁷, 37 µs at 10⁴, and 0.12 ms at 10³. The echo removes static strain, so T₂ is set by noise along the dislocations. This reproduces the measured order of magnitude.
- *Consequence:* the roadmap target F-3, "wafer-mapped T₂ > 1 ms on a 2- to 3-inch heteroepitaxial wafer", is unsupported today. The best heteroepitaxial T₂ is about 0.5 ms (preprint).

### 2c. Addressing NVs 15–30 nm apart (Q4, Q5, Q8, Q9)

| Method | Best result | Individual coherent control at < 30 nm, room temperature? |
|---|---|---|
| Spectral: different NV orientations, joint readout in one spot | 9.8 nm, coherent coupling [neumann2010natphys]; 25 nm, F = 0.67 [dolde2013]; F = 0.824 [dolde2014]; **9.5 nm, two-qubit fidelity 96.0 ± 2.5 % with 594 nm charge pre-selection** [joas2025] | **Yes: the only route demonstrated** |
| Spectral: optical zero-phonon line and strain | 3 NVs in one sub-diffraction cluster, crosstalk < 4 %, at 4 K [bersin2019] | Single-qubit only, cryogenic |
| Magnetic-field gradient | 1 G/nm, separate Rabi drive on NVs 135 nm apart [grinolds2011]; 0.11 G/nm microcoil, 96 nm, 97 % selectivity [zhang2017addr] | Not yet. 0.1 G/nm gives about 4 MHz at 15 nm, but readout is still joint |
| Sub-diffraction optics (STED, spin-RESOLFT, charge-state depletion, STORM) | Imaging to about 4–6 nm; spin control of NVs 100–150 nm apart [rittweger2009, maurer2010, chen2015csd, pfender2014] | Imaging yes; control at < 30 nm no |
| Dark-spin chain bus | Theory: chain spins 16–20 nm apart, 5–20 per link; assumes NV T₁ of 100–250 ms, about 250 K cooling, a donut readout beam and a field gradient [yao2012] | No (proposed) |
| Photoelectric readout | Single NV [siyushev2019], still focused light. (Optical spin-to-charge readout of a strongly coupled pair about 10 nm apart, decoded by a neural network [joliffe2024], is not photoelectric; corrected in v0.27) | No |

Text to add to README §5: "At 15–30 nm both NVs sit inside one laser spot (about 250 nm), so they cannot be addressed or read out optically one by one. Every room-temperature demonstration so far tells them apart spectrally, using NVs on different crystal axes whose lines sit about 30 MHz apart, and reads them out together [dolde2013], [joas2025]. Field gradients, sub-diffraction optics, and the dark-spin bus of Chapter 8 are the proposed routes to larger arrays."

---

## 3. All findings, by severity

Columns: **Claim** (short) · **Where** · **Verdict** (correct, needs qualification, wrong, unsupported) · **Evidence** · **Fix** · **Label**.

### Critical (8)

| ID | Claim | Where | Verdict | Evidence | Fix | Label |
|---|---|---|---|---|---|---|
| G6 ✔ | EV inverter loss advantage over SiC: median 3.8× (2.5–5.5×) | README:33,297; uncertainty.py:40-46; VALIDATION.md | wrong | Assumes full ionization; drift f_ion = 0.50 % at 300 K (code). Corrected ratio ≈ 0.27 (P10–P90 0.18–0.39) | Divide R_on by f_ion(T,N); add junction temperature as an input; report 300 K and 573 K; mobility μ(N_A) | proposed here |
| G7 | `ron_temperature_factor` divides by f_ion(T)/f_ion(300 K); E9.2 table | converter.py:37-44; E9:27-52 | wrong | Gives below-ideal R_on when hot (implies over 100 % ionization). Correct form: R_ideal·(T/300)^m / f_ion(T). Per switch (800 V, 300 A, 20 kHz, μ = 3800): 54 W at 300 K, 20 W at 573 K; ideal SiC is 30 W at 300 K; ideal GaN is 21 W | Fix the formula; replace the 3.8 W row | proposed here |
| G4 | 10 MV/cm used for wafer-scale material; dislocation risk "Medium" | materials.py:39; uncertainty.py:25; ch13:31 | wrong | Heteroepitaxial: 1.1–2 MV/cm measured [kwak2021, weippert2022, saha2021]; leakage hot spots [alvarez2014] | E_BR(D) and killer-defect survival; risk to High | demonstrated / proposed |
| G1 | "Reproducible 3-inch single-crystal wafer (2026)" | README:386; ch00:43; ch02:46,66; ch10:11; ch11:61; ch12:11,64; ch13:7,30; paper:21; wafer.py; materials.py; traveler.py | unsupported as peer-reviewed | News item only; no quality data | Section 2b wording; tag reported; stop using it for cost (ch12:64) or quality (F-3) | reported |
| E1 ✔ | RSA-2048 "about a year" vs "6.0 years" | README:473 vs README:37; E10:28 vs E10:80; paper | needs qualification | Two models (section 2a) | Single statement naming both | proposed here |
| E22 | Hydrogen plasma 600–800 °C (S08) after NV creation (S06–S07) | TRAVELER:225; traveler.py:241 | wrong | Hydrogen passivates NV centers deep into the crystal at 700–1000 °C [stacey2012] (arXiv read; volume and page from memory) | Mask qubit windows or reorder; add a rule to `thermal_violations()` | reported (physics) / proposed (fix) |
| Q1 ✔ | 0.67 = charge state ready 0.75 of the time; preparation is the bottleneck | README:35; paper:17,41; E5:54,72; action.py; experiments.py; validation.py:46-51 | wrong | Dolde 2013 normalized the data to charge-preselected and assumed near-unity initialization (re-read) | Withdraw; validation row → known discrepancy | demonstrated (source) |
| Q4 | Qubits within 15–30 nm, with no word on addressing | README:416; ch07:3; ch08 §8.3 | needs qualification | Section 2c | Add the paragraph and table | demonstrated / proposed |

### Major (33)

| ID | Claim | Where | Verdict | Evidence | Fix | Label |
|---|---|---|---|---|---|---|
| G2 | Wafer history 92 → 51 → 76 mm; "production 50–76 mm" | wafer.py:16-19; materials.py:39; ch02:66; ch12:11 | needs qualification | Mixes a one-off plate, a pilot and an announcement | Two series ("peer-reviewed largest", "announced") with labels | demonstrated / reported |
| G3 | Heteroepitaxial dislocations "10⁶–10⁸"; scorecard "10³ to 10⁷" | ch02:46,67; ch12:12 | needs qualification | Wafer-scale ≈ 2×10⁷; 10⁶ only locally; density falls with thickness [stehl2013] | `dislocation_cm2` per substrate class | demonstrated |
| G5 | F-3 "wafer-mapped T₂ > 1 ms" on heteroepitaxial | ch11:61; ch13:31 | unsupported | Section 2b | Strain model in `adamas.nv`; restate F-3 as a T₂ distribution versus etch-pit density | demonstrated / proposed |
| G8 | Hole mobility 3800 cm²/V·s baseline | ch01:14; materials.py:39; uncertainty.py:26 | needs qualification | Time-of-flight record never reproduced [isberg2002]; ab initio ≈ 1970 [sanders2021]; Hall ≈ 1870 [volpe2009]; falls with doping [pernot2010] | Baseline ≈ 2000; μ(N_A) in drift layers; label 3800 a record | demonstrated |
| G9 | Critical field "10 MV/cm, 33× silicon"; "10–20 kV single dies plausible" | README:97,121; ch01:12; E9:60 | needs qualification | Theoretical; measured ≥ 7.7 (homoepitaxial), 1–2 (heteroepitaxial) | State all three | demonstrated |
| G10 | BFOM "48,976×" silicon | README:33,180,365; ch01:48; paper:21 | needs qualification | Arithmetic right but compares diamond holes with silicon electrons; 5-digit false precision. 7.7 MV/cm and μ 2000 give about 12,000×; heteroepitaxial gives about 165× | Report a range and the carriers compared | proposed here |
| G11 | "Under 1 % of boron ionized at 300 K" | README:123,180,380; ch01:64; paper:21 | needs qualification | 0.57 % at 10¹⁷ but 1.6 % at 10¹⁶, about 5 % at 10¹⁵; compensation lowers it | State the doping range; nonzero compensation by default | demonstrated |
| G14 | 2608 / 3659 V; "beats silicon's limit by about 90×" | README:370; ch04:13-19; power.py; paper:28 | correct arithmetic, needs qualification | [saha2021] and [saha2022] confirmed; 3659 V on-resistance not verified (IEEE blocked). Lateral devices compared with vertical one-dimensional limits; silicon at fixed 0.3 MV/cm | Note lateral versus vertical; flag the derived value | demonstrated |
| G15 | "A vertical diamond MOSFET at even 1 % of the ideal limit would match GaN"; W-5 "1 mΩ·cm² (1 % of ideal)" | E9:55,75,87 | wrong | Loss ∝ √R: at 100× ideal it is 38 W versus 21 W for GaN; matching GaN needs ≤ 30× ideal; 1 mΩ·cm² at 3 kV is 1.9 % of ideal | Correct; state the junction temperature | proposed here |
| G16 | "Diamond 400 °C demonstrated" used as the converter ceiling; 400 °C logic | converter.py:18-19,30; E9:33,59; ch12:24; README:439-440 | needs qualification | One hydrogen-terminated FET, short-term [kawarada2014]; no diamond logic shown at 400 °C in the cited set | "400 °C, single device, short-term"; "high-temperature logic: not demonstrated" | demonstrated / proposed |
| E2 | Workload "6,000 logical, 3×10⁹ steps" | resource.py:27; paper:53 | needs qualification | 3×10⁹ is a Toffoli count, not serial steps; overstates the published runtime 3.2× | Label as upper bound or calibrate | proposed here |
| E4 | Superconducting "8 hours" (E10.1) versus "4 days" (E10.5b) | E10:11 vs 78-81 | needs qualification | 4 days uses today's measured Λ = 2.14 [google2025]: distance 95, 217 M qubits; 8 h assumes Λ ≈ 10 | Label the columns | demonstrated / proposed |
| E5 | Die "5.7 mm" at 1 µm pitch while every CNOT is a 25 µs dipolar link | E10:34,53; resource.py:136; E1:72-74; ch09 §9.3 | wrong (internally) | Coupling at 1 µm is about 0.05 Hz; four different pitches used | Name the inter-cell link (bus or photonic) with its time and error, or price a 25 nm pitch with spectral addressing | proposed here |
| E6 | Reference machine "5×10⁶ cells, 2×10⁷ qubits" | E10:59 | needs qualification | From the 2021 layout; the same chapter's model needs 67–142 M | Resize or label | proposed here |
| E7 | Requirement "link error below 1.3 %" | E10:63; README:469; E6:56 | needs qualification | 1.3 % is phenomenological break-even; circuit-level threshold ≈ 1 %; the machine assumes 0.3 %; best NV–NV is 4 % error [joas2025] | "≤ 0.3 % (as assumed); threshold ≈ 1 %" | proposed here |
| E8 | Gate G-2 "NV–NV fidelity > 0.95" | ch11:90 | wrong (too lax) | 5 % error is about 5× above threshold | G-2 ≥ 0.99, target 0.997 | proposed here |
| E9 | XZZX threshold 1.59 % versus 0.63 % at bias 100 | README:36; E6:106-107; paper:46; poster:38 | needs qualification | Repository's own numbers. Bias on CX/XCX needs bias-preserving CNOTs, impossible for two-level qubits [guillaud2019, puri2020]; two-level circuit-level study: 0.66–1.27 % [etxezarreta2025, preprint] | Call it an upper bound; rerun with bias only on CZ and η ≈ 5 on CX; keep the idle-dephasing result | proposed here |
| E10 | "399 M versus 67 M"; "about six times as many qubits" | README:37,285; E10:97-103 | needs qualification | Compares across noise models; same model gives 165 → 399 M (2.4×) and 142 → 67 M; 399/78 = 5.1 | Within-model ratios | proposed here |
| E23 | "Six-mask PDK-0" | README:465; E2:9-17,116; ch11:44; TRAVELER | wrong (inconsistent) | Traveler has 5 masks and no enhancement (ENH) step; the E/D logic variant needs it | Add ENH (partial channel oxidation [kitabayashi2017]); one mask count | proposed here |
| Q2 | "Coherence would allow 0.998" | README:35; E5:67-72; gate_budget.py | needs qualification | Assumes one gate with an e^-(t/T₂)³ envelope; Dolde applies two gates and names dephasing; p = 1 gives about 0.83–0.90; T₁ = 1.12 ms ignored | Range over p = 1–3, two gates, include T₁ | proposed here |
| Q3 | q = charge state × spin polarization | E5:36; paper:41 | wrong (internally) | With the package's own 82 % polarization, q ≈ 0.59, so F ≈ 0.55 < 0.67 | Redefine or remove | proposed here |
| Q5 | (111) alignment "removes a four-fold loss in addressability" | ch07:40; nv.py:22 | needs qualification | Every room-temperature pair relied on different orientations | State the trade-off: alignment helps sensing, hurts close pairs | demonstrated |
| Q6 | "Best room-temperature NV–NV fidelity is 0.82"; "below 15 nm for 99 %" | ch08:69 | wrong (outdated) | 96.0 ± 2.5 % at 9.5 nm [joas2025, already in references] | Update; reconcile with E5.1b | demonstrated |
| Q7 | C-8 "nuclear–nuclear entanglement across two NVs at 300 K", not yet reported | README:441; ch11:51,53 | wrong label | Dolde 2014 transferred entanglement to two nuclear spins about 25 nm apart | Relabel; keep the new parts (direct Bell tomography, ¹⁴N memories) as proposed | demonstrated |
| Q8 | Dark-spin bus "room (proposed)" | ch08:49,56 | needs qualification | Yao's assumptions (T₁ 100–250 ms, about 250 K, donut beam, gradient) | List them | proposed (theory) |
| Q9 | Photoelectric readout "needs no objective lens"; default interface | ch08:65; F-1 | needs qualification | Single-NV PDMR uses focused two-photon ionization, so it is still diffraction limited | Say so | demonstrated / proposed |
| Q18 | Contrast "about 30 %" versus model 45 % | README:126,182; ch06:38; photophysics.py; VALIDATION | inconsistent | From the model's own 82 % polarization the contrast is ≈ 0.31, matching the literature | Compute contrast from the polarized state | proposed here |
| Q23 | D1 teaches "why charge-state preparation limits fidelity"; "0.67 at q ≈ 0.75" | experiments.py:168-176; EXPERIMENTS.md:264,282 | unsupported | No addressing or readout plan for two NVs in one spot | Add a plan (different orientations, joint readout, 594 nm pre-selection); state the charge idea as a hypothesis | proposed here |
| E16 | Circuit threshold "about 1.2 %" next to "falls from 0.95 %" | E6:70; paper:46 | needs qualification | Two noise models; published matching-decoder values 0.57–1 % | State both; add a published circuit-level validation row | proposed here |
| E19 | "6.0 years (1.2 to 15.5)" | README:37 | needs qualification | Median 3.6 years; 1 ms sits at about P65 | Quote the median | proposed here |
| E20 | Baseline ratio 6.7× versus 7.8× versus "8×" | VALIDATION:33; paper:17,63; README:470 | inconsistent | √(R·C) metric versus the inverter model | Name the metric each time (superseded by G6) | proposed here |
| G19 | SiC field 2.5 (materials) versus 3.0 (uncertainty) | materials.py:33; uncertainty.py:28 | inconsistent | Two parameter sources | One source | proposed here |
| E29 | Experiment IDs collide (B3, C1, C2, D1 versus B-3, C-1, C-2); "gates above the fault-tolerance threshold" | E10; ch11; README:441 | needs qualification | Two ID sets; rong2015 is electron–nuclear | Separate prefixes; reword | demonstrated |

### Minor (31)

| ID | Claim | Where | Fix |
|---|---|---|---|
| G12 | Boron 0.37 eV; metallic above 3×10²⁰ | ch01:64,73 | N-dependent E_A; quote ≈ 4.5×10²⁰ [klein2007] |
| G13 | κ = 22, "5× copper" | ch01:78; README:122 | 5.5×; add κ(T); note the uniform-flux hot spot is 1.27× higher |
| G17 | First n-channel MOSFET 2024 | README:180,440; ch04:34 | "first, per the authors; phosphorus-doped channel; mobility at 300 °C" |
| G18 | p-channel on n-type body, 2024 [zhao2024] | ch04:35; ch05:14 | State what is new versus [matsumoto2016] |
| G20 | "Boron implantation is poor" | ch03:95; ch12:14 | "Immature" (1651 V implanted diode [saha2023sbd]) |
| G21 | "Like SiC around 2001 or silicon around 1972" | ch13:7; README:386 | "By diameter; far behind by defect density" |
| G22 | Lateral R_on scaled as BV²; vertical C_oss for a lateral device | converter.py:73-74; E9:53 | Fixed contact term; note the approximation |
| G24 | HPHT plates "up to roughly 10 mm"; mosaic "2 inch" | ch02:30,45 | Mosaic is not single-crystal; source the HPHT size |
| E3 | "20 million, 8 hours at 1 µs" | E10:11; scaling.py:4 | Note the reaction-time assumption |
| E11 | "E10 still uses the standard code, so it is conservative" | E6:113 | Stale; point to E10.5c/d |
| E12 | p_L ≈ 0.1(p/p_th)^((d+1)/2) attributed to [fowler2012] | E6:19; qec.py; README:129 | Fowler 2012 is 0.03(p/0.57 %)^d_e; cite the rule-of-thumb source |
| E13 | 2d² − 1 qubits [fowler2012] | E6:13; qec.py | Cite a rotated-layout source |
| E14 ✔ | Distance table d = 17 and 23 | E6:25-26; qec.py | Floating-point boundary (0.1·0.1⁸ = 1.0000000000000005e-9): exact answers d = 15 and 21 |
| E15 | 3.1 % versus 2.93 % [wang2003] | E6:41; VALIDATION; paper | Add "matching-decoder value" (correct otherwise) |
| E17 | Readout "below a tenth of T₂" versus "below about 1 %" | paper:17 vs E6:73-75 | State both criteria |
| E18 | Λ 4.03 / 3.56 / 2.64 | numbers.tex; paper:46 | "Extrapolated from d ≤ 7" |
| E21 | "< 1 % of one 76 mm wafer" | E10:38 | "< 2 %" at 10 % yield |
| E24 | 0.1–1 µm RF gaps by wet gold etch | TRAVELER:301 | E-beam lift-off or ion milling below 1 µm |
| E25 | Tri-acid clean | TRAVELER:61-72 | Add: never boil to dryness (anhydrous perchloric acid is explosive); no organics on the bench |
| E26 | ¹⁵N 2.5–10 keV; anneal; ALD option B "about 2 kV" | TRAVELER S06, S07, S13 | Verify the 2 kV value in kawarada2017 |
| E27 | High-NA "26 × 33 mm field" | E1:43 | High-NA EUV uses a 26 × 16.5 mm half field |
| E28 | "52 figures" | ch11:18; DEVELOPMENT_UBUNTU:48; E8:14 | 53; generate from the figure list |
| Q10 | neumann2010natphys listed as "two NVs entangled" | ch08:48 | Coherent coupling only |
| Q12 | Pair yield 10⁻⁴; "20 nm apertures" | ch07:30-31,69; experiments.py:173 | Demonstrated pairs used MeV ions (Neumann: 18 MeV, 21 % N→NV conversion, not a pair yield; Dolde: 1 MeV, about 2 % simulated pair success; checked in v0.28) |
| Q15 | A∥(¹⁴N) = −2.16, P = −4.95 MHz [felton2009] | ch06:21-22; nv.py:15 | Felton gives −2.147 and −5.016; re-cite or change |
| Q16 | T₂ 1.8 / 2.4 ms | ch06:58-62 | Add the T₂* ≈ 1.5 ms record [herbschleb2019] |
| Q21 | "Tens of thousands of gate operations" | README:410; ch08:13 | True for electron–nuclear; NV–NV gives T₂/t_g of about 10–400 |
| Q22 | Ω = A/√3 selective pulse, 0.99999 | ch08:38; register.py | ¹⁴N (I = 1): a third line leaves ≈ 2.7 % excitation |
| Q24 | A1: < 1 mW 532 nm module, red filter foil | experiments.py:33-41 | Add infrared-block and shortpass filters; check power with a meter |
| Q25 | B1 US$3,000–10,000 | experiments.py:86 | Re-source; likely US$5–12k (reviewer's estimate) |
| Q27 | "mₛ = 0 is about 30 % brighter" | README:126; action.py:36 | "±1 is about 30 % dimmer" |
| G23, Q11, Q13, Q14, Q17, Q19, Q20, Q26 | — | — | Checked correct (section 4) |

---

## 4. Checked and correct

- **NV constants:** D = 2870 MHz, dD/dT = −74.2 kHz/K, γₑ = 28.03 GHz/T [doherty2013, acosta2010].
- **Dipolar coupling:** 52 MHz·nm³/r³; [joas2025]'s 119.8 kHz at ≤ 9.54 nm matches 2 × 52/r³.
- **Stored Dolde 2013 pair parameters:** 25 ± 2 nm, 4.93 kHz, T₂ 150/514 µs, F = 0.67 ± 0.04, and 0.824 in 2014.
- **Charge state:** NV⁻ fraction 70–75 % under green light [aslam2013].
- **Room-temperature results:** error correction [waldherr2014]; gates 99.995 % and 99.2 % [rong2015]; T₂ of 1.8 ms and 2.4 ms.
- **Saha devices:** 2608 V / 19.74 mΩ·cm² and 2568 V / 7.54 mΩ·cm² [saha2021, saha2022].
- **Literature anchors:** Gidney–Ekerå assumptions; Google 2025 Λ = 2.14 ± 0.02, 1.1 µs, 0.143 % per cycle; Wang 2003 2.93 %.
- **Lithography:** every number in E1 recomputed exactly.
- **Logic:** E/D inverter current about 1 mA.
- **Reproducibility:** every runtime, die size and Λ reproduces from the code. TRAVELER.md is byte-identical to its generator, and all 127 tests collect.

## 5. Strongest and weakest links

**Strongest**
1. **Reproducibility.** Every number the audit recomputed matches the code, and the generated documents match their generators.
2. **Single-qubit physics.** NV constants, coherence records, and room-temperature error correction are accurate and well cited.
3. **Honest framing in many places.** Chapter 7's pair-yield bound, "no single-shot electron readout at 300 K", and the 0.3 % versus 0.82 gap stated openly.
4. **Device arithmetic.** Baliga limits, Saha's figures, and the ionization solver are correct.

**Weakest**
1. **The power headline (G6, G7, G4).** It leaves out the material's own deep-dopant physics and treats heteroepitaxial wafers as if they were HPHT-grade. Diamond's real case is hot operation and lateral hole-gas devices, not a 300 K bulk-doped switch.
2. **The two-qubit gate story (Q1–Q3, Q6).** The "preparation is the bottleneck" headline contradicts its source, and the state of the art is two years out of date.
3. **The machine has no defined link between cells (E5–E8).** Geometry, link error and decision gates do not agree with each other or with demonstrated fidelities.
4. **Addressing (Q4, Q5).** It is missing everywhere, and one recommendation removes the only working route.
5. **The qubit fab variant cannot be built as written (E22, E23).**

## 6. Proposed fix plan (after your approval)

| Batch | Contents | Regenerates |
|---|---|---|
| **F1 Physics models** | G6/G7 ionization-aware R_on(T); μ(N_A); E_BR(D) and killer-defect survival; strain-limited T₂*(D); compensation default; E14 tolerance; Q18 contrast from the polarized state; gate budget with p = 1–3, two gates, T₁ (Q2, Q3) | Power Lab, Equations in Action, uncertainty, Sobol, validation, figures 28–30 and 49–52, numbers.tex |
| **F2 Machine model** | E1/E2 calibrated schedule; E5 explicit link and pitch; E9 bias only on CZ, η ≈ 5 on CX; within-model ratios (E10); G-2 ≥ 0.99 | Resource tables (about 6 min), figures 33, 50–52, Machine Builder, E10 |
| **F3 Text and labels** | G1–G3, G8–G11, G14–G17, Q1, Q4–Q10, Q15–Q16, Q21–Q27, E3–E4, E6–E8, E11–E13, E15–E21, E27–E29; demonstrated, reported and proposed labels; README §5 addressing; one runtime statement | README, chapters, paper, talk, poster |
| **F4 Process** | E22 hydrogen-plasma rule and step order; E23 ENH step and one mask count; E24–E26 | Traveler, process page, PDK-0 |
| **F5 v0.26 software** | S1–S15 (below) | Site, desktop app |
| **F6 References** | About 40 new entries (status K) from this audit; run `make verify` | Bibliography |

Each batch ends with tests, `adamas build docs`, `make figures site`, and a gate summary.

---

## 7. Unreleased v0.26 code review (S1–S15)

| ID | Severity | Finding | Fix |
|---|---|---|---|
| S1 | medium | Echo scene says "300× longer than T₂*", should be 1200× (`action_scenes.js:301`) | `S.t2 / 0.5` |
| S2 | medium | Plugged-in numbers can go stale after a fast drag (90 ms throttle without a trailing update) | Trailing update |
| S3 | medium | Play/Tour resets the yield and g2 scenes every frame (the auto variable is in their reset key) | Leave it out of the key, or pick another auto variable |
| S4 | medium | `adamas app` can fail and leave `site/` empty when only some web libraries are installed | Check every vendor source, or fall back to online |
| S5 | medium | `adamas app --out DIR` can delete a non-site folder | Refuse a non-empty folder without a marker |
| S6 | medium | The service worker serves new HTML with old cached scripts after a deploy | Network-first for same-origin scripts and styles, or hashed file names |
| S7 | low | Arrhenius scene: N_D > N_A shows 4×10⁴⁵ Ω·cm | Clamp, or label it n-type |
| S8 | low | Surface scene: p_L > 1 at p = 2 % and d = 25 | Clamp and label as saturated |
| S9 | low | Murphy yield loses precision at tiny A·D₀ (JavaScript and Python) | `-expm1(-x)/x` |
| S10 | low | "cos 90° = 1.8×10⁻¹⁶ mT" | Round to 0 |
| S11 | low | Markers and curves leave three charts (heat, dipole, FET) | Fit the axes |
| S12 | low | Desktop window icon not packaged | Add it to `files` |
| S13 | low | Download page picks arm64 for Intel Macs and offers the AppImage to Android | Detect better |
| S14 | low | Desktop pull-request check misses changes under `adamas/` | Widen the path filter |
| S15 | low | `adamas app` request logging; Electron permission requests not denied | Subclass the handler; `setPermissionRequestHandler` deny |

Checked sound: the `app://` path-traversal guard, sandbox and context isolation, the Content-Security-Policy, the CI artifact layout, and the 14 scenes at every slider extreme (no exceptions, no NaN).

## 8. Sources the reviewers could not open

IEEE Xplore (the [saha2023] abstract), HAL ([volpe2010]), nature.com full text ([schreck2017]), PubMed Central, Crossref, and doi.org. Values taken from memory or summary pages are marked in the reviewer notes and must be checked before they ship (rule: never invent).

## 9. Fix status in v0.27.0

The fixes of section 6 were approved and applied in v0.27.0. Every number below is regenerated by the package (`adamas build docs`, `python -m adamas.paper`, `make figures`).

| Batch | Status | What changed the story |
|---|---|---|
| F1 Physics models | Done | Bulk-doped drift divided by $f_{ion}$ (0.50 % at 300 K, 14.8 % at 523 K): SiC ÷ diamond loss 0.40 at 300 K, 1.9 at 523 K. Mobility baseline 2000; $E_c(D)$ and killer-defect survival; dislocation-strain $T_2^*$; measured contrast 31 %; Q1 withdrawn, coherence range 0.78–0.998 kept as a known discrepancy; ¹⁴N hyperfine 2.147 MHz; distance table d = 15 and 21 |
| F2 Machine model | Done | RSA-2048 steps calibrated to the published 8 h (1.07 × 10⁹): 2.1 years at 1 ms readout, 6.0 years as the Toffoli upper bound. Inter-cell link named (`resource.LINK`, proposed). CZ-native circuits with bias on CZ and at most 5 on CNOT: XZZX 1.81 % vs 0.86 % at bias 100 (3.25 % upper bound). Within-model ratio 173 M vs 58 M (3.0×). XZZX no longer dominates: it nearly ties without bias, EVPI 2.4 M qubits. G-2 ≥ 0.99 |
| F3 Text and labels | Done | README, chapters 00–13, E1–E11, paper, talk, poster, course, explorer, infographic, labs, talk notes |
| F4 Process | Done | Hydrogen-plasma rule for the qubit variant, ENH mask (S11E), 20 steps, safety notes |
| F5 v0.26 software | Done | S1–S15 |
| F6 References | Done | 23 new entries (part K, status K), metadata checked on publisher, arXiv, or institutional pages; Crossref verification still to run (`make verify`, `make apply-verify`) |

Deferred or open: the experiment-ID rename of E29 (the two ID lists are explained instead, because the roadmap IDs are cross-referenced in README, E2, and E8); copper's thermal conductivity, the high-pressure plate size, and the A1 filter prices are marked unsourced; the bias of NV two-qubit gates and the residual CNOT bias remain assumptions.

### Status after v0.28.0

Copper's thermal conductivity [ho1972] and the high-pressure plate size [stoupin2016] are now sourced; the addressing issue (section 2c) has a tested model and lab (`adamas.addressing`), and the gate-bias argument has a Stim-checked propagation model (`adamas.gatebias`). What remains deferred or assumed, and why, is kept in one place: [STATUS.md](STATUS.md).

### Status after v0.68.0 (CORPSE on the option A sequencer)

No new references. The sequencer change is checked by simulation: the Verilog's output changes, now with a phase bit, equal the Python model's for every demo, the refusal cases (not echo, π not a multiple of 6, 7T over 16 bits) and the largest CORPSE π that fits (π = 28,086 steps). The flip-flop count, 195, is from Yosys's generic mapping, as before. The infidelities come from `adamas.bloch.hyperfine_case` at the Rabi frequencies where π is exactly 6 and 12 steps.

### Status after v0.67.0 (CORPSE, a pulse for detuning)

One new reference, cummins2003, entered by hand from its arXiv page (quant-ph/0208092, read through a fetch agent on 26 December 2026) with status K until `make verify`; no DOI was typed. The CORPSE angles are computed from its formulas, and a test checks them against the paper's Table I (420°, 300°, 60° at 180°; 367.6°, 345.1°, 7.6° at 30°). Every other new number is computed by `adamas.bloch` from cited inputs (T₁, T₂, and the 14N hyperfine |A∥| = 2.147 MHz [felton2009] already in `adamas.nv`); the shorter T₂ values stay illustrative.

### Status after v0.66.0 (speaker notes tied to the package)

No new numbers and no new references. The speaker notes' numbers are now checked: package numbers against `paper.numbers()`, the rest against a source list in `adamas.talk.NOTE_FIXED` (citation keys, `adamas.qdl`, `adamas.materials`, `adamas.experiments` and paper inputs). One stale value was corrected (0.784 to the package's 0.78 on slide 8).

### Status after v0.65.0 (composite pulses with decay)

No new references. Every new number is computed by `adamas.bloch` from cited inputs (T₂ [balasubramanian2009], T₁ [jarmola2012], the BB1 phases [wimperis1994]) and from the two Rabi frequencies already used by the sequencer (the P6 design and the B1 simulated truth); the shorter T₂ values are labeled illustrative. A test checks that with no decay the new six-state average equals the existing gate fidelity to 10⁻¹², that decay only adds error, and that the break-even error separates the two regimes.

### Status after v0.64.0 (one motion layer)

No new references; one cited number (1.5 kHz, [kim2019cmos]) in STATUS. The change is presentation only: the GSAP scroll reveals, the home path line and the Process and Fab step entrances now use `motion.js`, which keeps the motion rules (moves, fades and draws only; off under reduced motion; restores the page). One behavior changed on purpose: `.reveal` sections are no longer hidden by the stylesheet, so a page whose motion library fails to load still shows everything. A test checks that no page, package file or vendor entry loads GSAP. The option A front end was checked against [kim2019cmos] and left open, with the reason in STATUS.

### Status after v0.63.0 (option A's pulse sequencer)

One new reference, a web page read on 22 December 2026 (status V): the Tiny Tapeout HDL page with the required top-module ports, which the Verilog follows and a test checks. The step length comes from the clock limit already cited; the 3 µs and 300 ns of the program are read from the B1 experiment text, and a test checks that. The Verilog and the Python model are independent implementations of the same timing, and the test compares them change by change in simulation; the claim stays "simulated". The rounding numbers use the existing gate-infidelity function of `adamas.bloch` and the P6 design values, which are ADAMAS design values and are labeled so. The review found that parameters were lost if run rose in the cycle shifting stopped; they now load on the falling edge of the shift enable, and the testbench does exactly that. It also led to registered outputs (no decode glitches on the counting windows), a corrected pad-rate sentence (one-step gates switch at the full clock rate, so gates stay at two steps or more), and edge cases in the comparison test (windows that meet, one-step segments, the 16-bit maximum).

### Status after v0.62.0 (the tapeout track)

Four new references, all web pages read on 21 December 2026 (status V with the access date): the Tiny Tapeout specifications, the Element Six electronic-grade plate datasheet, TNO's planned diamond chip fab and Fraunhofer IAF's diamond service. The CMOS chip figures come from [kim2019cmos] and [ibrahim2021], already in the database. Shuttle fees are computed from the Atlas prices (M29), read by the module (the Tiny Tapeout pin prices are parsed from the Atlas note); the bill of materials reads M52 and M55 and keeps EUR and USD apart. Every need and block carries a label from the allowed set and cites only keys that exist; the 4 K tin-vacancy integration is marked cryogenic inside its row, and the options are labeled proposed. The review moved the cryogenic tag from the whole joining row (which also holds a room-temperature chip) to the 4 K sentence, bounded option B's fee, and fixed one citation that covered only one of the two CMOS chips. Option A's 2x2 size and 2 analog pins are ADAMAS choices and are labeled so.

### Status after v0.61.0 (an animated talk and a motion layer)

No new numbers or references. The web deck is converted from the talk's LaTeX source, with every macro filled by `paper.numbers()`, and a test checks that each macro the talk uses appears with the package's value and that no LaTeX survives. Motion is presentation only: it never changes text or numbers, and a one-time manual browser check (not an automated test) found the final frames match the reduced-motion render. The review found LaTeX leaking onto three slides (an escaped space, a superscript, a space after the micro sign); the converter now rejects any backslash, brace, superscript or subscript mark it leaves, and the test checks each slide's numbers on that slide. The library is MIT-licensed and pinned to one version, and a test keeps that version the same in the page code, `package.json` and the offline vendor list. One stale hand-typed count in the talk source ("22 web pages") was replaced with words.

### Status after v0.60.0 (build ideas)

Every idea is labeled proposed. Its anchor is an existing use case of one of its parts, copied with that use's label and sources, and a test checks it against the library; part statuses, routes and machines are read, and a test checks that the ideas' own text holds no digits. The one new result, that the power-switch thermometer breaks the hydrogen rule, comes from the traveler's existing rule. The review narrowed claims that went past their sources (the MRI (magnetic resonance imaging) agent, the hyperpolarized chip, the maser receiver, the hot-spot thermometer) and fixed one wrong flow. No new numbers or references.

### Status after v0.59.0 (the sensor variant follows its routes)

No new numbers or references. The sensor variant's skip list now equals the steps its Device Library routes leave out, and a test keeps them equal; the S06 aperture check is marked not run for it, with the reason. Skipping the grown layer is labeled an ADAMAS route choice.

### Status after v0.58.0 (traveler checks that fit each variant)

The qubit variant's S03 window is read from the S03 parameter text and its sources, so the check and the parameter cannot disagree; a test also ties it to the cap on the blueprint. No new numbers or references. The change fixes a real inconsistency: the qubit route of the Fab Journey showed a 1 to 5 µm pass window for a 50 to 100 nm cap.

### Status after v0.57.0 (layer thicknesses on the blueprint)

Every thickness on sheet 2 is read from the traveler text (`adamas.traveler`), not typed in, and a test checks it against that text and its sources. Values the traveler gives only as examples are labeled so, and layers it gives no thickness for say so. The one new number, the 17 nm by which the implant depth bound (mean plus three straggles) stays inside the cap, is computed from the S06 implant rule and the S03 cap thickness; channeling tails are not modeled. The drawing is still not to scale.

### Status after v0.56.0 (a blueprint of the qubit tile)

The blueprint is a schematic and says so on every sheet (NOT TO SCALE in the header and the title block). It adds no numbers of its own: each block's status, temperature and key number are read from the Device Library, and the two dimensions are computed by tested code with their method printed. The photonic link is drawn as cryogenic only; the room-temperature links are dashed boxes badged proposed, and the dark-spin chain is a faded wire tagged [P]. The review before release corrected the drawing: red light now goes to the photodiode and photocurrent to an amplifier, RF drive reaches the nuclei, every cell is served by its reset, electrodes and collector, the gate-voltage driver and amplifier are marked as ADAMAS design instead of borrowing the chiplet's demonstrated badge, the packaged sensor module is no longer listed as a tile part, the NV depth is measured from the diamond surface with its energies read from traveler step S06 and its source [pezzagna2010], and the NVs sit beside the gold line rather than under it. The page says that a demonstrated badge means the part was shown on its own and that the whole tile has not been built.

### Status after v0.55.0 (real pulses and composite pulses)

The fidelities are simulated with exact rotations and no decay; the ε² and ε⁶ scalings are checked numerically and BB1's lack of gain against detuning is tested and stated. The error sizes are illustrative. The release says nothing about the gate fidelity of real NV hardware.

### Status after v0.54.0 (a fuller Qubit Lab)

The lab's relaxation, light and shots are simulated: each spin follows the exact Bloch equations (checked against the Lindblad equation, now including the pumping term), and the echo's e^(−τ/T₂) decay is checked against the closed form. The pumping rate is illustrative and the shots are ideal; both are labeled in the lab and in STATUS. Nothing here is a measurement.

### Status after v0.53.0 (qubits on the Bloch sphere)

Every Bloch-sphere picture is simulated from exact solutions: the Bloch equations agree with the Lindblad master equation to 1e-10 on random inputs, and |r|² + C² = 1 is checked on 50 random pure states. Only T₁, T₂ (cited), the thermal z (computed) and the pumped z (simulated by `adamas.photophysics`) are physical inputs; all pulse and detuning values in the scenes are illustrative and say so. The scenes show what one spin or one pair does; they make no claim about gate fidelity or about how NV qubits compare with superconducting qubits.

### Status after v0.52.0 (small drifts in the pilot line)

The CUSUM and EWMA comparison is simulated, with thresholds calibrated by simulation rather than taken from published tables, so all three charts share one false-alarm rate. It shows that charts with memory catch a small drift more often; it does not show that a 1σ drift is the one that matters for a diamond line. page1954 and roberts1959 are entered by hand (status K) until `make verify` runs.

### Status after v0.51.0 (clustered killer defects)

The negative-binomial result is simulated with illustrative inputs (α = 0.5, a 10 mm die); it shows that the yield model must be chosen from the measured spread of defect counts, not that diamond defects cluster with this α. The 98.5 % agreement rate is over 200 simulated lines with a target coverage of 97.47 % per check, within the run-to-run uncertainty.

### Status after v0.50.0 (error correction against both error types)

The nine-qubit code's failure probability is a closed-form result checked by exhaustive decoding, labeled simulated. The 0.079 break-even holds only for the stated noise model (independent bit and phase flips of equal probability, perfect gates); it is not a threshold for NV hardware, and no nine-qubit code on room-temperature NV registers is claimed.

### Status after v0.49.0 (Fab Journey photos)

A photo is shown only with a license read from Wikimedia Commons by code, never one typed from a search result. The build container cannot reach Commons, so this release ships the fetcher, its license filter and its tests, and the page rendering (checked with a stand-in image that was removed before commit); the photos arrive when `make photos` runs on a machine that can reach Commons. Until then every step says no open photo is logged, as before. Captions say when a photo shows a related tool rather than the diamond process itself (S03, S19).

### Status after v0.48.0 (last machines priced)

A price in the Atlas is a published figure, never a quote estimated by this repository. For the five machines that had none, the only published figures are marketplace listings (growth machines and high-pressure high-temperature (HPHT) plates), a substrate whose growth method is not stated, general femtosecond laser time, and a magnetometer rental. Each is labeled for what it is: marketplace listings say so and that the supplier is not named; stand-ins are marked as the closest listed tool; the navigation test lists what is not priced. A free map is noted in text rather than entered as a zero price.

### Status after v0.47.0 (open items closed)

v0.47.0 changes no model; it re-reads sources. Values that came from preprints are labeled reported, never demonstrated, and the two device numbers it fills carry their conditions (one NV in HPHT diamond under bias; a 0.54 µm pixel over a 46 µm field). A preprint's published version replaces it only where a page printed the journal and volume (and the article number or pages where printed; the mccloskey2024 article number is still open), and a route whose numbers were read from the preprint says so; DOIs are left to `make apply-verify`. Where a source still states nothing (a maser anneal, an undercut time, a commercial kerf), the text says "not stated" rather than estimating. One route changed meaning: the microchiplet array (R26) is now marked cryogenic because its measurements were made below 4 K.

### Status after v0.46.0 (Step Services)

v0.46.0 gives every traveler step at least one route that performs it; S11E's only route is a retrofit, and its level comes from the paper the step itself cites. The rule from v0.45.0 stays: a route raises a step's level only if it performs that step, and a test checks that each route's steps belong to its stage. "In production" is used only where a vendor states diamond (Raman and photoluminescence mapping, an NV quality-control service, a cutter for single-crystal diamond); the independent review removed gold metallization of customer diamond from S09 (the stack is not stated and S09 needs gold directly on the hydrogen-terminated surface), took Pt/Au and Ti/Pt/Au contacts off S09, and moved a datasheet off S01; general tools that do not state diamond (a maskless aligner, a hot chuck) are retrofits. Company statements without numbers are marked, research groups are named by their authors rather than affiliations the sources did not state, and safety notes point to institutional training (perchloric acid). Facts the research could not confirm were left out, among them an ALD or annealing service for diamond, a probe-station model used at 400 °C, and kerf numbers for a commercial cutter.

### Status after v0.45.0 (Retrofit Map)

The Retrofit Map separates three things that are easy to blur: a process sold today for diamond, a process shown once on diamond in a paper, and a mature silicon or silicon carbide process that has not been run on diamond. Only the first two are labeled as real; the third is a proposal of this repository. Company statements without a paper (three-inch and 200 mm wafers, a CMP service's roughness, a plasma tool's roughness) are marked as such in the text, and a test fails if the marking is dropped. Products are tied to the device type they show is possible and are never compared with superconducting or other qubits; the two-qubit room-temperature accelerator is reported with its qubit count. Facts that the research could not confirm were left out (for example a magnetometer launch page that does not name NV is listed as 'NV not named', and a hyperpolarization product that uses parahydrogen rather than NV was excluded). The independent review found that mapping whole stages to steps inflated step maturity (heat spreaders made the packaging step look in production); each route now lists the steps it performs and a test checks it. It also found a wrong route cross-reference, citations printed twice, a magnetometer badge resting on a material, affiliations and a launch date beyond the sources, and missing acronym expansions; all were fixed, and tests now check cross-references and duplicate citations.

### Status after v0.44.0 (traveler parameters; CI green)

Continuous integration had failed on every branch since v0.35.0, on Python 3.10 only: a generated page printed a floating-point round-off (about 6 × 10⁻¹⁶) whose last digit differs between numerical library builds, so the test that the page matches its generator failed. Pages now print only numbers that are stable across platforms; this one states the tested bound (below 10⁻¹²). The fix was reproduced on Python 3.10 with the library versions CI installs before it was pushed. Four step sheets gain parameters read from their sources; where only a review by the same author could be read (the p-i-n diode), the step cites the review for what it states and keeps the rest marked to source.

### Status after v0.43.0 (Atlas prices for most of the rest)

The Atlas now prices 33 of 60 machines from published pages (was 22), and only 5 are unpriced (was 16): the MPCVD reactor, HPHT press and heteroepitaxy stack (no maker publishes a price), laser writing of vacancies (no service exists) and the navigation test vehicle. Nothing was estimated to fill a gap. Where the published tool is not the diamond tool (femtosecond laser machining of glass and sapphire for diamond cutting, sample polishers and a chemical-mechanical polisher not stated for diamond, for diamond polishing, photoluminescence spectrometers for photoluminescence mapping, a general microscope for a polarizing one, a curve tracer listed for packaged discrete devices), the row says "closest listed tool, not the same". Where a price covers only part of a machine, the row names what is left out, so no reader takes a power meter for a power analyzer, a lock-in price for the whole readout chain or a gamma rate for proton time. Store prices from resellers are labeled as such, and every source lists both the date it states and the date it was read. The University of Washington Molecular Analysis Facility page no longer shows its 1 September 2023 date and now also lists rates from 1 January 2027; the current values used here are unchanged.

### Status after v0.42.0 (device numbers confirmed)

Seven device figures of merit move from "to confirm" to values read from the papers, each with its conditions (ensemble or single NV, field, volume, bandwidth). Two do not, and say why instead of borrowing a number from a review: the electrolytic-gate paper reports a charge-state shift but no NV⁻ fraction, and the quantum diamond microscope review gives no per-pixel figure in the parts read. A test pins every confirmed value to its paper.

### Status after v0.41.0 (traveler extension steps)

No device page shows a missing build step any more: the eleven extra steps are written as step sheets, and code checks that each parameter cites a paper or is an ADAMAS rule. The evidence label is the step's own: of the eleven, seven were done at room temperature in the cited work, one (the microring cavity) needs cryogenic operation, and three (spin chains, optomechanical membrane, ferromagnet bus) are proposals with no fabricated device; the ferromagnet proposal runs at 0.1 K, and its row says so. Where the paper read did not give a parameter (p-i-n doping levels, tip mounting, nanodiamond size, the maser diamond's irradiation), the sheet says *to source* rather than filling it in.

### Status after v0.40.0 (Machines and Facilities Atlas)

The Atlas closes most of the long-open "Atlas prices" item without inventing a number: 22 machines carry prices read from published rate sheets and store pages (each a reference with the date read), 20 carry the experiment parts-list estimates, labeled as such, 1 is included in another machine's line, 1 costs nothing (open-source software), and 16 are unpriced with a stated reason. A test fails if a machine has no price kind or two, if a sourced price cites a reference that is not in the database as fetched, or if an estimate does not match its parts list. Where the published tool is not the Atlas tool (a probe station without analyzer, a research implanter for the low-energy ¹⁵N implanter, rapid thermal anneal for the high-vacuum furnace, time-of-flight for dynamic SIMS, a wafer bonder for a die bonder), the row and the phase pages say "closest listed tool, not the same". A golden test pins every sourced number, so a change must be re-checked against its page. Rates come mostly from one university, so they are examples, not ranges; [STATUS.md](STATUS.md) lists what is left.

### Status after v0.39.0 (build phase P8)

P8 (frontier) completes the build program as an evidence ledger. Every win it claims is backed by a comparison computed over sourced parameter ranges or by a cited measurement, and code rejects claims that contradict a decisive comparison, wins without evidence, and readiness levels above what the evidence allows; three inflated-claim twins check each rule. The ledger reports that an idealized bulk-doped diamond switch loses to silicon carbide at room temperature and wins only with both at silicon carbide's 250 °C ceiling; that win is computed for an undemonstrated device, is undecided against cooled silicon carbide, and the demonstrated diamond device still loses. Five twins check the rules, including point values used as proof and citations pointing the wrong way. Open items are in [STATUS.md](STATUS.md).

### Status after v0.38.0 (build phase P7)

P7 (pilot line) is written with two code-evaluated checks (process in statistical control, yield explained by killer defects). The wafer size is sourced [kim2021], the chart follows [shewhart1931] with limits widened and stated, and the yield model is [murphy1964], which the simulation reproduces exactly (formula checked by quadrature, sampler by Monte Carlo); D₀ comes from separate defect-monitor wafers so the yield check is not circular; every other input is labeled illustrative; each check has a degraded twin that must fail. The product question is answered only as good dies per wafer: no price is sourced, so no product is called profitable. Open items are in [STATUS.md](STATUS.md).

### Status after v0.37.0 (build phase P6)

P6 (integration) is written with three code-evaluated checks (coherence kept through bonding, on-chip drive, repetition-code gain). The drive criterion is an ADAMAS design value from QDL-27, the logical error rate from [shor1995] and the protocol from [waldherr2014]; every other input is labeled illustrative or an ADAMAS target; each check has a degraded twin that must fail. The code's break-even error rate is computed and tested, and the page states that the code helps only above it. Each check's wrong-pass rate with the truth on its limit is simulated and tested against what k allows. The phase is not priced. Open items are in [STATUS.md](STATUS.md).

### Status after v0.36.0 (build phase P5)

P5 (placement) is written with three code-evaluated checks (conversion yield, coupled pairs, Bell fidelity). The yield, its limit and the fidelity put in are sourced; every other input is labeled illustrative; each check has a degraded twin that must fail. The Bell threshold of 1/2 and the parity estimator are checked by tests rather than asserted. The coherence-limited budget's known discrepancy with the published 0.67 is carried, not resolved. Open items are in [STATUS.md](STATUS.md).

### Status after v0.35.0 (Entanglement Lab)

The request to communicate "purely through entanglement" is answered as impossible, with the no-communication theorem [ghirardi1980] checked by code rather than asserted. Teleportation and entanglement-based key distribution are presented with their classical channel; every NV network experiment cited is labeled cryogenic; the room-temperature memory idea is labeled proposed. The six new references await Crossref verification ([STATUS.md](STATUS.md)).

### Status after v0.34.0 (build phase P4)

P4 (devices) is written with four code-evaluated checks on the PDK-0 monitor die (contact resistance, threshold matching, mobility, threshold), limits taken from traveler steps S08 and S17, every input labeled illustrative, and a degraded twin per test that must fail. Open items are in [STATUS.md](STATUS.md).

### Status after v0.33.0 (build phase P3)

P3 (single NV) is written with three code-evaluated tests (antibunching, the ¹⁴N hyperfine triplet, nuclear-spin Rabi). Every input except the hyperfine constant is labeled illustrative, each test has a degraded twin that must fail, and the gate is designed so a correct setup passes at least 95 % of the time (checked over 400 simulated runs in docs/build/P3_single_nv.md). Open items are in [STATUS.md](STATUS.md).

### Status after v0.31.0 (Quantum Device Library review)

A Grill Me review of the device mapping before the Quantum Device Library (docs/devices) corrected six points, each now enforced by tests/test_qdl.py: the "transistor" analogy covers two different devices (the electron-nuclear conditional gate, CNOT 0.9992 [xie2023], and the NV-NV dipolar coupler); the coupler's Bell fidelity (0.824 [dolde2014]) and gate fidelity (0.960 ± 0.025 [joas2025]) are different metrics and are kept in separate fields; the microwave line is classical, and the proposed quantum wire is the dark-spin bus [yao2012]; the photonic link is cryogenic only (zero-phonon fraction about 0.03 at room temperature [faraon2011]); readout gains nuclear single-shot readout at room temperature (0.96 in 120 ms [dreau2013]); the "resistor" analogy names both the 50 Ω termination and optical reset. Superconducting qubits are cited at their operating temperature (below 20 mK [krinner2019]) wherever a comparison could be read. Numbers still to confirm from their papers and build steps missing from the traveler are listed in [STATUS.md](STATUS.md).
