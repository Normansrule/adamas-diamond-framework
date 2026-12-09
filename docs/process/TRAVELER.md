# Process traveler T1: diamond transistors with optional NV windows

_Generated from `adamas/traveler.py` (`make traveler`); edit the Python, not this file. Interactive version: [process.html](https://normansrule.github.io/adamas-diamond-framework/process.html)._

**Read this first.** Parameters are starting points from the cited literature, not a qualified recipe; tune each on your tools with the PDK-0 monitor die ([E2](../expert/E2_process_integration_and_pdk.md)). Pass criteria marked ADAMAS are this repository's targets. Safety notes summarize hazards and never replace your facility's training.

![Process flow](../img/fig41_process_flow.png)

## Variants

| Variant | Steps skipped | Note |
|---|---|---|
| Power switch (EV, grid, data center) | S06, S07, S11E, S18 | High-temperature ALD (option B) for 400 °C and kilovolt operation, or NO₂ + low-temperature ALD (option A) for the highest current. |
| RF power amplifier (5G, radar, space) | S06, S07, S11E, S18 | NO₂ doping + thin low-temperature ALD (option A); gate length 0.1 to 1 µm by electron-beam lithography. |
| High-temperature / radiation-hard logic | S06, S07, S12, S18 | No NO₂ (it desorbs when hot); high-temperature ALD (option B); E/D logic cells of PDK-0. |
| NV quantum sensor (magnetometer) | S03, S04, S05, S08, S09, S10, S11, S11E, S12, S13, S14, S15, S16, S17 | NV steps only, as the sensor routes of the Device Library run them: where a route makes NVs, a blanket implant (a dense ensemble or a low dose for single centers) into the polished plate inspected at S01, with no grown layer and no alignment marks, then the anneal, an oxygen surface, and optical and microwave test (ADAMAS route choice). |
| Room-temperature qubit register chip | S12 | Full flow with ¹²C cap, aperture implant, photocurrent electrodes on the QELEC layer; no NO₂ near qubits. S08 must use the low-temperature hydrogen option: a 600 to 800 °C hydrogen plasma would turn the NV centers made in S06 and S07 into dark NVH (proposed route, not yet qualified). |

![Thermal budget](../img/fig42_thermal_budget.png)

![Cross-sections](../img/fig43_cross_sections.png)

## S01 · Incoming substrate inspection

*Module: Incoming · peak temperature 25 °C*

**Why.** Every later step inherits the substrate's defects: dislocations become leakage paths, polishing damage roughens the channel, nitrogen and silicon impurities add unwanted color centers.

**Equipment.** Optical microscope with differential interference contrast; Cross-polarized imaging (birefringence); Raman spectrometer (532 nm); Atomic force microscope.

| Parameter | Starting point | Source |
|---|---|---|
| Orientation | (100), miscut under 3° | [friel2009] |
| Grade | Electronic-grade CVD (N < 5 ppb) for qubits; heteroepitaxial or HPHT acceptable for power | [friel2009] [schreck2017] |
| Size | 3 × 3 mm plates; 2-inch heteroepitaxial wafers (3-inch announced by industry, no quality data yet) | [kim2021] [qu2024] [e6orbray2026] |

| Check | Pass criterion | Source |
|---|---|---|
| Raman 1332 cm⁻¹ line width | ≤ 3 cm⁻¹ | ADAMAS |
| Surface roughness Ra (AFM, 5 × 5 µm) | ≤ 1 nm | ADAMAS |
| No scratches or pits visible at 50× | pass / fail | ADAMAS |

**Safety.** Handle with plastic or diamond-safe tweezers; edges chip.

| Symptom | Likely cause | Action |
|---|---|---|
| Broad Raman line or strong birefringence | High dislocation or strain density | Reject for devices; use for process development only |

**Silicon, for comparison.** Silicon wafers arrive with sub-nanometer roughness and near-zero dislocations; inspection is statistical, not per piece.

## S02 · Oxidizing acid clean

*Module: Clean and grow · peak temperature 200 °C*

**Why.** Removes graphitic (non-diamond) carbon, metals, and organics, and leaves an oxygen-terminated reference surface.

**Equipment.** Dedicated wet bench for hot oxidizing acids; Quartz beaker and hot plate; Ultrasonic solvent bath.

| Parameter | Starting point | Source |
|---|---|---|
| Acid mixture | Boiling H₂SO₄ : HNO₃ : HClO₄ (1:1:1, 'tri-acid') or H₂SO₄ : HNO₃ (3:1) where perchloric use is not permitted | [sangtawesin2019] |
| Temperature and time | About 170 to 200 °C, 30 min to several hours | [sangtawesin2019] |
| Follow-up | DI water rinse, acetone and isopropanol ultrasonic 10 min each, N₂ dry | ADAMAS |

| Check | Pass criterion | Source |
|---|---|---|
| Water contact angle (oxygen-terminated: hydrophilic) | ≤ 30 ° | ADAMAS |
| No residue under dark-field microscopy | pass / fail | ADAMAS |

**Safety.** Perchloric acid only in a perchloric-rated hood with wash-down; perchlorate residues are explosive. Hot concentrated acids: face shield, acid apron, heavy gloves; never add organics. Never boil a perchloric mixture to dryness: hot sulfuric acid can dehydrate HClO₄ to explosive anhydrous perchloric acid; top up or stop well before the volume falls.

| Symptom | Likely cause | Action |
|---|---|---|
| Hydrophobic patches remain | Incomplete oxidation or organic film | Repeat clean; extend time |

**Silicon, for comparison.** Silicon uses the RCA clean and a dilute-HF dip to strip native oxide; diamond has no native oxide to strip.

## S03 · Homoepitaxial buffer growth (MPCVD)

*Module: Clean and grow · peak temperature 950 °C*

**Why.** Buries polishing damage and substrate impurities under fresh, controlled diamond; for qubits a ¹²C-enriched cap removes the nuclear-spin bath.

**Equipment.** Microwave plasma CVD reactor (2.45 GHz); Pyrometer; Mass-flow controllers for H₂, CH₄ (¹²CH₄ for qubits).

| Parameter | Starting point | Source |
|---|---|---|
| Pre-growth H₂ plasma etch | 10 to 30 min to remove subsurface damage | [tallaire2013] |
| Gas | CH₄/H₂ about 0.5 to 4%; residual nitrogen below 1 ppm (electronic grade below 200 ppb) | [lu2013] [bolshakov2020] [teraji2015] |
| Pressure, temperature | About 100 to 300 Torr, 800 to 1000 °C substrate | [lu2013] [bolshakov2020] |
| Thickness | 1 to 5 µm for devices; 50 to 100 nm ¹²C cap for qubits | [teraji2015] [balasubramanian2009] |

| Check | Pass criterion | Source |
|---|---|---|
| Hillock density (DIC microscope) | ≤ 1000 cm⁻² | ADAMAS |
| PL: no SiV (737 nm) or strong NV (637 nm) signal from the layer | pass / fail | ADAMAS |
| Layer thickness | 1 to 5 µm; room-temperature qubit register chip variant: 0.05 to 0.1 µm [teraji2015] [balasubramanian2009] | ADAMAS |

**Safety.** Hydrogen and methane are flammable: leak-checked lines, gas detectors, interlocked exhaust. Microwave leakage check after any maintenance.

| Symptom | Likely cause | Action |
|---|---|---|
| Unepitaxial crystallites / hillocks | Too much CH₄ or dirty substrate | Lower CH₄, longer H₂ etch, better clean |
| Strong NV or SiV photoluminescence | Nitrogen leak or silicon from quartz window | Leak-check, purify gas, shield quartz |

**Silicon, for comparison.** Silicon epitaxy (CVD from silane or trichlorosilane) is routine at 300 mm; diamond growth is slow and small.

## S04 · Post-growth clean and inspection

*Module: Clean and grow · peak temperature 200 °C*

**Why.** Growth leaves a hydrogen-terminated, possibly graphitic surface; a second oxidizing clean restores the oxygen-terminated reference state for lithography.

**Equipment.** As S02.

| Parameter | Starting point | Source |
|---|---|---|
| Recipe | Repeat S02 | [sangtawesin2019] |

| Check | Pass criterion | Source |
|---|---|---|
| Water contact angle | ≤ 30 ° | ADAMAS |

**Safety.** As S02.

| Symptom | Likely cause | Action |
|---|---|---|
| Film delaminates in acid | Stress from growth | Anneal or regrow thinner |

**Silicon, for comparison.** No equivalent: silicon's native oxide makes the surface state predictable.

## S05 · Etched alignment marks

*Module: Clean and grow · peak temperature 120 °C*

**Why.** Every later mask, including the nanoscale nitrogen apertures, aligns to these. They must be etched into diamond because the NV anneal (S07) exceeds gold's melting point (1064 °C).

**Equipment.** Optical or electron-beam lithography; Hard mask evaporator (Al or SiO₂); Inductively coupled O₂/Ar plasma etcher.

| Parameter | Starting point | Source |
|---|---|---|
| Mask | Al or SiO₂ hard mask, lift-off | ADAMAS |
| Etch | O₂/Ar inductively coupled plasma, 200 to 500 nm deep | [hauf2011] |
| Strip | Mask wet etch, then S02 clean | ADAMAS |

| Check | Pass criterion | Source |
|---|---|---|
| Mark depth (profilometer) | 150 to 600 nm | ADAMAS |
| Marks visible in the electron-beam tool | pass / fail | ADAMAS |

**Safety.** Plasma tools: standard interlocks; chlorine-free recipes only.

| Symptom | Likely cause | Action |
|---|---|---|
| Micromasking pillars in the etched field | Sputtered mask material | Lower bias power; cleaner mask |

**Silicon, for comparison.** Silicon uses the same idea (zero-level marks), usually etched into the wafer.

## S06 · Nitrogen implantation through apertures

*Module: Quantum option · peak temperature 25 °C*

**Why.** Places nitrogen where qubits are wanted (layer QIMPLANT of PDK-0). Depth and dose set how many NV centers form and how close they sit to the surface.

**Equipment.** Electron-beam lithography (PMMA apertures, 20 to 50 nm); Low-energy ion implanter with ¹⁵N⁺ source; SRIM for depth planning.

| Parameter | Starting point | Source |
|---|---|---|
| Isotope | ¹⁵N⁺ (distinguishes implanted from native ¹⁴N) | [pezzagna2010] |
| Energy | 2.5 to 10 keV → about 5 to 15 nm mean depth | [pezzagna2010] [ziegler2010] |
| Dose | 10⁸ to 10¹¹ cm⁻² for single centers; up to 10¹³ cm⁻² for sensing ensembles | [pezzagna2010] |

| Check | Pass criterion | Source |
|---|---|---|
| Aperture diameter (SEM of test field) | 10 to 60 nm; NV quantum sensor variant: not run (blanket implant, no apertures) | ADAMAS |
| Implant dose logged | pass / fail | ADAMAS |

**Safety.** Ion implanter: radiation (X-ray) interlocks and high voltage.

| Symptom | Likely cause | Action |
|---|---|---|
| Too few or too many NV per site | Dose or aperture size | Calibrate conversion yield on the witness array; adjust dose |

**Silicon, for comparison.** Silicon implants dopants the same way, but at 10¹⁴ to 10¹⁵ cm⁻² and for electrical, not quantum, purposes.

## S07 · Vacancy anneal and oxygen re-termination

*Module: Quantum option · peak temperature 1100 °C*

**Why.** Heating makes vacancies mobile; when one meets an implanted nitrogen it forms an NV center. The oxidizing clean then stabilizes the negative charge state that is the qubit.

**Equipment.** High-vacuum furnace (below 10⁻⁶ mbar) or forming-gas furnace; Tri-acid bench (S02).

| Parameter | Starting point | Source |
|---|---|---|
| Anneal | 800 to 1100 °C, 1 to 3 h, high vacuum (prevents surface etching) | [pezzagna2010] |
| Yield to expect | About 1% at 2.5 to 5 keV, rising with energy | [pezzagna2010] |
| Re-termination | Tri-acid clean (S02) → oxygen surface; NV⁻ stable near the surface | [hauf2011] [sangtawesin2019] |

| Check | Pass criterion | Source |
|---|---|---|
| NV conversion yield (confocal count ÷ implanted N) | ≥ 0.5 % | [pezzagna2010] |
| Echo T₂ of shallow NV (depth about 10 nm) | ≥ 10 µs | ADAMAS |
| NV⁻ fraction under green light | ≥ 0.7 | [aslam2013] |

**Safety.** Furnace hot-zone burns; vacuum implosion shielding.

| Symptom | Likely cause | Action |
|---|---|---|
| Low yield, dark surface layer | Residual oxygen etched the surface during anneal | Better vacuum; lower temperature; forming gas |
| Short T₂ | Surface spins or implant damage | Higher anneal temperature, oxygen annealing, deeper NV |

**Silicon, for comparison.** Silicon's implant anneal activates dopants (rapid thermal anneal around 1000 °C); here the anneal manufactures a defect on purpose.

## S08 · Hydrogen termination (H₂ plasma)

*Module: Transistor front end · peak temperature 800 °C*

**Why.** Creates the C–H surface whose negative electron affinity lets adsorbed acceptors pull electrons out, leaving the two-dimensional hole gas that is the transistor channel. No dopant atoms are involved.

**Equipment.** MPCVD reactor in pure H₂.

| Parameter | Starting point | Source |
|---|---|---|
| Plasma | Pure H₂, about 600 to 800 °C, 5 to 30 min (wafers without NV centers) | [kawarada2023] |
| Cool-down | In H₂ to below about 300 °C before venting | [kawarada2023] |
| Wafers that already hold NV centers (qubit variant) | Do NOT run the hot plasma: hydrogen at 700 to 1000 °C passivates NV into dark NVH deep into the crystal, and annealing does not restore it. Use atomic hydrogen from a remote plasma or hot filament with the substrate below about 500 °C, keep the NV windows masked, and track a witness ensemble (proposed, not yet qualified) | [stacey2012] |

| Check | Pass criterion | Source |
|---|---|---|
| Water contact angle (hydrophobic) | ≥ 75 ° | ADAMAS |
| Sheet resistance in air (Van der Pauw) | 3 to 30 kΩ/sq | ADAMAS |
| Witness NV ensemble photoluminescence after S08, qubit variant (% of before) | ≥ 90 % | ADAMAS |

**Safety.** As S03 (hydrogen plasma).

| Symptom | Likely cause | Action |
|---|---|---|
| High sheet resistance | Incomplete termination or exposure to oxidizers | Repeat plasma; store in clean N₂; proceed to S09 within hours |
| Witness ensemble goes dark | Hydrogen passivation of NV centers (too hot, or windows unmasked) | Lower the temperature; improve the window mask; consider forming NVs after the transistor module |

**Silicon, for comparison.** No equivalent. Silicon channels form by inversion under the gate, not by surface chemistry.

## S09 · Blanket gold deposition

*Module: Transistor front end · peak temperature 80 °C*

**Why.** Gold forms a low-resistance contact to the hole gas and protects the fragile C–H surface from every later resist and solvent.

**Equipment.** Electron-beam evaporator.

| Parameter | Starting point | Source |
|---|---|---|
| Film | About 100 nm Au directly on C–H, no adhesion layer | [kawarada2023] |

| Check | Pass criterion | Source |
|---|---|---|
| Au thickness (crystal monitor) | 80 to 120 nm | ADAMAS |

**Safety.** Evaporator high voltage and X-rays; standard training.

| Symptom | Likely cause | Action |
|---|---|---|
| Gold peels during lift-off or tape test | Contaminated surface | Shorten time between S08 and S09; gentler resist strip |

**Silicon, for comparison.** Silicon forms contacts by silicidation (Ni, Co, Ti) after doping the source and drain.

## S10 · Mask 1 (OHMIC + ISO): gold pattern and oxygen-plasma isolation

*Module: Transistor front end · peak temperature 120 °C*

**Why.** Gold is removed everywhere except the device areas; the uncovered C–H is converted to C–O by an oxygen plasma, which kills the hole gas. One mask isolates every transistor and returns the NV windows to an oxygen surface.

**Equipment.** Mask aligner or laser writer (PDK-0 layers OHMIC and ISO); KI/I₂ gold etchant; O₂ plasma asher or UV-ozone.

| Parameter | Starting point | Source |
|---|---|---|
| Gold etch | KI/I₂ at room temperature until clear | [kawarada2023] |
| Isolation | Low-power O₂ plasma or UV-ozone, a few minutes | [kawarada2014] |

| Check | Pass criterion | Source |
|---|---|---|
| Leakage between isolated pads at 20 V | ≤ 1 nA | ADAMAS |
| NV windows oxygen-terminated (contact angle below 30°) | pass / fail | ADAMAS |

**Safety.** Iodine-based etchant stains and irritates: gloves, goggles.

| Symptom | Likely cause | Action |
|---|---|---|
| Pads short together | Incomplete oxidation or gold residue | Extend plasma; inspect at 100× |

**Silicon, for comparison.** Silicon isolates devices with shallow-trench isolation: etch, oxide fill, and chemical-mechanical polish.

## S11 · Mask 2 (GATE opening): self-aligned channel

*Module: Transistor front end · peak temperature 120 °C*

**Why.** Opening a gap in the gold defines the channel length; the gold on either side becomes source and drain, self-aligned to the channel.

**Equipment.** Optical lithography (gaps above 1 µm) or electron-beam lithography (0.1 to 1 µm); KI/I₂.

| Parameter | Starting point | Source |
|---|---|---|
| Gap | 2 µm (PDK-0 rule) for logic, by wet KI/I₂ etch; 0.1 to 1 µm for RF by electron-beam lift-off or argon ion milling, because a wet gold etch undercuts by about the film thickness | [kawarada2023] |

| Check | Pass criterion | Source |
|---|---|---|
| Channel length (SEM) | 0.1 to 10 µm | ADAMAS |
| No gold residue in the gap | pass / fail | ADAMAS |

**Safety.** As S10.

| Symptom | Likely cause | Action |
|---|---|---|
| Undercut widens the gap | Over-etch | Time the etch; calibrate on test gaps |

**Silicon, for comparison.** Silicon uses a self-aligned polysilicon or metal gate, with implants aligned to it.

## S11E · Mask 3 (ENH): partial C–O channel for enhancement-mode FETs

*Module: Transistor front end · peak temperature 120 °C*

**Why.** Oxidizing part of the channel removes the hole gas there until the gate pulls it back, which makes a normally-off (enhancement-mode) transistor. Logic needs both flavors: depletion-mode loads and enhancement-mode drivers (E/D logic).

**Equipment.** Mask aligner or electron-beam lithography (PDK-0 layer ENH); O₂ plasma asher or UV-ozone.

| Parameter | Starting point | Source |
|---|---|---|
| Partial oxidation | Expose a fraction of the channel length to O₂ plasma or UV-ozone through resist openings; tune the oxidized fraction to set the threshold | [kitabayashi2017] |

| Check | Pass criterion | Source |
|---|---|---|
| Enhancement FETs normally off (drain current at V_GS = 0 below 1% of on-current) | pass / fail | ADAMAS |
| Depletion FETs still conduct at V_GS = 0 | pass / fail | ADAMAS |

**Safety.** As S10 (plasma; resist solvents).

| Symptom | Likely cause | Action |
|---|---|---|
| All FETs normally off | Mask misaligned or over-oxidized | Shorter exposure; check ENH alignment to the gap |

**Silicon, for comparison.** Silicon sets thresholds with channel implants (one implant mask per threshold flavor).

## S12 · NO₂ exposure (option A, high-current devices)

*Module: Transistor front end · peak temperature 25 °C*

**Why.** NO₂ is a strong surface acceptor: it raises the hole density toward 10¹⁴ cm⁻², lowering on-resistance. It must be locked in immediately by the ALD cap (S13).

**Equipment.** Sealed exposure chamber with 2% NO₂ in N₂; Gas cabinet with NO₂ detector.

| Parameter | Starting point | Source |
|---|---|---|
| Gas | 2% NO₂ in N₂, room temperature | [kasu2012] [hirama2012] |
| Saturation | Hole density saturates near 9 × 10¹³ cm⁻² above about 300 ppm | [sato2013] |
| Duration | Until the sheet resistance of a test structure saturates | [kubovic2009] |

| Check | Pass criterion | Source |
|---|---|---|
| Sheet resistance after exposure (from the saturated hole density of [sato2013] and a typical mobility) | 0.5 to 5 kΩ/sq | ADAMAS |

**Safety.** NO₂ is highly toxic: gas cabinet, continuous monitoring, exhausted enclosure, buddy system.

| Symptom | Likely cause | Action |
|---|---|---|
| Resistance recovers after exposure | NO₂ desorbs before capping | Minimize delay to ALD; low-temperature ALD first cycles |

**Silicon, for comparison.** No equivalent. Silicon doping is by implantation and anneal.

## S13 · Atomic-layer-deposited Al₂O₃ gate insulator and passivation

*Module: Transistor front end · peak temperature 450 °C*

**Why.** Al₂O₃ is both the gate insulator and the cap that stabilizes the hole gas. Deposition temperature sets the trade-off: hot ALD survives high-temperature operation; cold ALD keeps NO₂.

**Equipment.** Thermal ALD (trimethylaluminium + H₂O); Ellipsometer and silicon witness piece.

| Parameter | Starting point | Source |
|---|---|---|
| Option A (with NO₂) | ≤ 150 °C, about 10 nm | [kasu2012] [hirama2012] |
| Option B (high temperature, high voltage) | About 450 °C, 100 to 200 nm; enables 400 °C operation and about 2 kV | [kawarada2014] [kawarada2017] |

| Check | Pass criterion | Source |
|---|---|---|
| Thickness on witness (ellipsometry) | 8 to 220 nm | ADAMAS |
| C–V hysteresis on MOS capacitor | ≤ 0.5 V | ADAMAS |

**Safety.** Trimethylaluminium is pyrophoric: sealed source, trained operators, never open to air.

| Symptom | Likely cause | Action |
|---|---|---|
| Large C–V hysteresis | Traps at the interface or in the oxide | Adjust temperature; post-deposition anneal within the thermal budget |

**Silicon, for comparison.** Silicon also uses ALD high-κ oxides (HfO₂) at advanced nodes, over a thin SiO₂ interface layer.

## S14 · Mask 4 (GATE metal)

*Module: Back end · peak temperature 120 °C*

**Why.** The gate electrode sits on Al₂O₃ over the channel and must overlap the gap on both sides so the whole channel is controlled.

**Equipment.** Lithography; Evaporator; Lift-off bath.

| Parameter | Starting point | Source |
|---|---|---|
| Metal | Al, Au, or Ti/Au (for example 10/80 nm) | [kasu2012] [kawarada2023] |
| Overlap | At least 2 λ beyond the gap (PDK-0 rule) | ADAMAS |

| Check | Pass criterion | Source |
|---|---|---|
| Gate leakage at maximum gate voltage | ≤ 1 µA/mm | ADAMAS |

**Safety.** Solvents for lift-off: fume hood.

| Symptom | Likely cause | Action |
|---|---|---|
| Gate shorts to source or drain | ALD pinholes or misalignment | Thicker ALD; check overlay |

**Silicon, for comparison.** Similar: metal gate definition, but silicon uses gate-last replacement flows at advanced nodes.

## S15 · Mask 5 (VIA): open Al₂O₃ over contacts

*Module: Back end · peak temperature 25 °C*

**Why.** Contacts need bare gold; the oxide is removed only where pads and probes land.

**Equipment.** Lithography; Buffered oxide etch (HF-based).

| Parameter | Starting point | Source |
|---|---|---|
| Etch | 10:1 buffered oxide etch, timed to the ALD thickness | ADAMAS |

| Check | Pass criterion | Source |
|---|---|---|
| Via resistance (Kelvin structure) | ≤ 1 Ω | ADAMAS |

**Safety.** Hydrofluoric acid: HF-specific training, calcium gluconate gel at hand, never work alone.

| Symptom | Likely cause | Action |
|---|---|---|
| Open vias | Under-etch | Extend etch; check with a probe on a test pad |

**Silicon, for comparison.** Silicon opens contacts through a thick dielectric by plasma etch, then fills tungsten plugs.

## S16 · Mask 6 (METAL2): interconnect and pads

*Module: Back end · peak temperature 120 °C*

**Why.** Connects transistors into cells and brings every node to probe pads; the photocurrent electrodes and microwave line for qubits (QELEC) are drawn here too.

**Equipment.** Lithography; Evaporator; Lift-off.

| Parameter | Starting point | Source |
|---|---|---|
| Metal | Ti/Au, for example 20/130 nm | ADAMAS |

| Check | Pass criterion | Source |
|---|---|---|
| Line resistance on the serpentine monitor | ≤ 0.5 Ω/sq | ADAMAS |
| Comb-to-serpentine leakage | ≤ 1 nA | [stapper1983] |

**Safety.** As S14.

| Symptom | Likely cause | Action |
|---|---|---|
| Opens on the serpentine | Particles or lift-off tearing | Clean room discipline; bilayer resist |

**Silicon, for comparison.** Silicon uses a copper damascene stack with ten or more layers.

## S17 · Parametric test (PDK-0 monitor die)

*Module: Test and ship · peak temperature 400 °C*

**Why.** Turns the wafer into numbers that calibrate every ADAMAS model: contact resistance, sheet resistance, threshold voltages, mismatch, defect density, and gate delay.

**Equipment.** Probe station with hot chuck (to 400 °C); Semiconductor parameter analyzer; C–V meter; Oscilloscope for ring oscillators.

| Parameter | Starting point | Source |
|---|---|---|
| Structures | TLM, van der Pauw, MOS capacitor, FET array (W/L × 4), serpentine-comb, ring oscillators | [liu2017] |
| Temperatures | 25, 200, and 300 °C (to 400 °C for option B) | [kawarada2014] |

| Check | Pass criterion | Source |
|---|---|---|
| Contact resistance (TLM) | ≤ 10 Ω·mm | ADAMAS |
| On/off current ratio | ≥ 1e+06 | ADAMAS |
| Ring-oscillator period vs ADAMAS model | 0.5 to 2 ratio | ADAMAS |
| Threshold spread σ(V_T) on 4-device groups | ≤ 200 mV | [pelgrom1989] |

**Safety.** Hot chuck burns; high-voltage breakdown tests only behind shields.

| Symptom | Likely cause | Action |
|---|---|---|
| Threshold drift during hot test | Mobile charge or NO₂ desorption | Use option B oxide for hot operation |

**Silicon, for comparison.** Same idea: process-control monitors in the scribe lines of every wafer.

## S18 · Quantum test (NV windows)

*Module: Test and ship · peak temperature 25 °C*

**Why.** Measures the numbers that decide whether qubits work: resonance contrast, coherence, and charge-state stability. They feed the gate budget of chapter E5.

**Equipment.** Confocal microscope (532 nm excitation, 650 to 800 nm detection); Microwave source and stripline; Photocurrent amplifier (optional).

| Parameter | Starting point | Source |
|---|---|---|
| Sequence | ODMR, Rabi, Hahn echo, charge-state PL spectrum (575 nm NV⁰, 637 nm NV⁻ zero-phonon lines) | [doherty2013] [aslam2013] |

| Check | Pass criterion | Source |
|---|---|---|
| ODMR contrast (single NV) | ≥ 15 % | [gruber1997] |
| Echo T₂ | ≥ 10 µs | ADAMAS |
| NV⁻ fraction | ≥ 0.7 | [aslam2013] |

**Safety.** Class 3B/4 laser: interlocked enclosure, wavelength-rated eyewear.

| Symptom | Likely cause | Action |
|---|---|---|
| Low NV⁻ fraction | Residual C–H or surface band bending near windows | Re-oxidize windows; keep QIMPLANT at least 5 µm from channels (PDK rule) |

**Silicon, for comparison.** No equivalent in silicon CMOS.

## S19 · Dicing and high-temperature packaging

*Module: Test and ship · peak temperature 350 °C*

**Why.** Diamond's advantage is operating hot; the package must not become the limit.

**Equipment.** Laser dicing; Die bonder; Wire bonder (Au).

| Parameter | Starting point | Source |
|---|---|---|
| Dicing | Laser scribing (diamond cannot be sawn economically) | ADAMAS |
| Die attach | Au–Sn eutectic or sintered silver for above 200 °C | [lutz2018] |

| Check | Pass criterion | Source |
|---|---|---|
| Post-dicing chipping at edges | ≤ 20 µm | ADAMAS |
| Wire-bond pull strength | ≥ 3 gf | ADAMAS |

**Safety.** Laser dicing fumes: local extraction.

| Symptom | Likely cause | Action |
|---|---|---|
| Die attach voids | Poor wetting on diamond | Metallize back side (Ti/Pt/Au) |

**Silicon, for comparison.** Silicon is sawn with blades and packaged with organic die-attach limited to about 150 to 175 °C.

## Extension steps (device-specific, outside T1)

Eleven devices in the Quantum Device Library add one step to T1. Each is written below with its evidence label: **demonstrated** (done at room temperature in the cited work), **cryogenic** (the cited result needs cryogenic operation) or **proposed** (no fabricated device; marked proposed · cryogenic when the proposal assumes cold operation). A parameter the source does not give is marked *to source*.

| Step | Title | After | Devices | Label |
|---|---|---|---|---|
| X07a | p-i-n doped growth (boron and phosphorus layers) | S03 | QDL-07 | demonstrated |
| X09a | Nanophotonic etch (nanopillars or waveguides) | S07 | QDL-09 | demonstrated |
| X10a | Dark-spin chain placement | S06 | QDL-10 | proposed |
| X11a | Nanophotonic etch (cavity) | S07 | QDL-11 | cryogenic |
| X13a | Optomechanical resonator fabrication | S07 | QDL-13 | proposed |
| X14a | Released diamond nanobeam | S07 | QDL-14 | demonstrated |
| X15a | Ferromagnet strip deposition | S13 | QDL-15 | proposed · cryogenic |
| X17a | Pillar tip etch and cantilever mount | S07 | QDL-17 | demonstrated |
| X20a | Nanodiamond milling and surface treatment | S07 | QDL-20 | demonstrated |
| X25a | Cavity assembly (sapphire or dielectric resonator) | S07 | QDL-25 | demonstrated |
| X27a | CMOS die from a multi-project wafer (MPW) shuttle | S19 | QDL-27 | demonstrated |

### X07a · p-i-n doped growth (boron and phosphorus layers)

*Evidence: **demonstrated** · after S03 · devices QDL-07 · peak temperature not given by the source · Atlas M01, M23*

**Why.** An NV center inside the intrinsic layer of a diamond p-i-n diode can be driven electrically: injected electrons and holes recombine at the defect, which then emits single photons at room temperature.

**Equipment.** MPCVD reactor with diborane and phosphine (or trimethylboron) doping lines; SIMS for dopant profiles; Ti/Pt/Au contacts (traveler S09 to S10).

| Parameter | Value | Source |
|---|---|---|
| Structure | Single neutral NV center in the intrinsic layer of a p-i-n diode | [mizuochi2012] |
| Substrate and layers | High-pressure high-temperature (HPHT) boron-doped p-type substrate; intrinsic and phosphorus-doped n-type layers grown by chemical vapor deposition (CVD); NV centers made by ion implantation and annealing | [mizuochi2014] |
| Doping | Phosphorus about 1 × 10¹⁸ cm⁻³ (n-layer), boron about 1 × 10¹⁹ cm⁻³ (p-type substrate) | [mizuochi2014] |
| Contacts | Au/Pt/Ti electrodes on the n and p surfaces, wire-bonded | [mizuochi2014] |
| Operating point | About 4 × 10⁴ photons per second from one neutral NV center at 14 mA injection current, room temperature | [mizuochi2012] |
| Layer thicknesses, growth temperature, gas mix, substrate orientation | Not given in the author's review [mizuochi2014]; the full paper [mizuochi2012] could not be read; to source | [mizuochi2012] |

| Check | Pass criterion | Source |
|---|---|---|
| Electroluminescence from a single center at room temperature | pass / fail | [mizuochi2012] |
| Diode rectifies (forward current, low reverse leakage) | pass / fail | ADAMAS (about nine orders of magnitude at 30 V reported [mizuochi2014]) |

**Safety.** Phosphine and diborane are highly toxic and pyrophoric: gas cabinets, detectors and the facility's toxic-gas training are mandatory.

| Symptom | Likely cause | Action |
|---|---|---|
| No n-type conduction | Phosphorus not incorporated or compensated | Check SIMS profile, growth orientation and nitrogen background |

**Silicon, for comparison.** Silicon p-n junctions are made by implantation or diffusion in minutes; diamond n-type doping is the hard part.

### X09a · Nanophotonic etch (nanopillars or waveguides)

*Evidence: **demonstrated** · after S07 · devices QDL-09 · peak temperature not given by the source · Atlas M12, M16, M10*

**Why.** A pillar or waveguide around an NV center guides its light out of the high-index diamond, so more photons reach the detector at lower laser power.

**Equipment.** Electron-beam lithography; ICP-RIE with oxygen (and chlorine for angled etching); HF bath for mask removal; Faraday cage for angled etching.

| Parameter | Value | Source |
|---|---|---|
| Pillar size | About 200 nm diameter, 2 µm long | [babinec2010] |
| Mask | FOx-17 spin-on glass (negative e-beam resist) diluted 1:2 in MIBK; removed in HF | [babinec2010] [hausmann2010] |
| Pillar etch | Oxygen ICP-RIE, 30 sccm O₂, 100 W bias, 10 mTorr, ICP 600 to 1000 W, about 10 min | [babinec2010] |
| Etch rate | 190 to 240 nm/min in single-crystal diamond | [hausmann2010] |
| Waveguides (angled etch) | About 200 nm titanium mask; 50 sccm O₂ + 2 sccm Cl₂, 700 W ICP, 100 W RF, 10 mTorr; Faraday cage at about 45° gives about 35° sidewalls | [burek2012] |
| Clean | Boiling nitric, perchloric and sulfuric acid (as traveler S02) | [hausmann2010] |

| Check | Pass criterion | Source |
|---|---|---|
| Saturated count rate, pillar over unpatterned diamond | ≥ 5 × | ADAMAS (about ten-fold reported [babinec2010]) |
| g⁽²⁾(0) below 0.5 on the chosen pillar | pass / fail | [babinec2010] |

**Safety.** HF: calcium gluconate gel at hand and HF-specific training. Chlorine is toxic and corrosive: interlocked gas cabinet. Hot tri-acid: face shield, acid hood.

| Symptom | Likely cause | Action |
|---|---|---|
| Pillars taper or break | Mask erodes or too much bias | Thicker or harder mask (Al₂O₃ resists best [hausmann2010]), lower bias |
| No NV in the pillar | NV density too low for random placement | Raise implant dose or align pillars to located NVs |

**Silicon, for comparison.** Silicon photonics etches waveguides at wafer scale with deep-UV lithography; diamond nanophotonics is still chip-scale.

### X10a · Dark-spin chain placement

*Evidence: **proposed** · after S06 · devices QDL-10 · peak temperature not given by the source · Atlas M20, M21*

**Why.** A chain of optically dark nitrogen spins between two NV registers carries quantum information over hundreds of nanometres without photons.

**Equipment.** Low-energy nitrogen implanter; Aperture mask or scanning-probe implantation; Vacuum anneal (traveler S07).

| Parameter | Value | Source |
|---|---|---|
| Chain spacing | About 16 to 18 nm (16 nm for a 7-spin chain, 18.1 nm for an 18-spin chain in the proposal's examples) | [yao2012] |
| Chain length | About 5 spins for 100 nm, about 20 for 500 nm | [yao2012] |
| Register spacing | Plaquettes about 100 to 500 nm apart | [yao2012] |
| Placement process | Implantation and anneal with about 40 % NV conversion assumed; operation at room temperature, with optional cooling to about 50 K | [yao2012] |
| State of the art | No published process places nitrogen chains at this pitch | ADAMAS |

| Check | Pass criterion | Source |
|---|---|---|
| Mean chain spacing | ≤ 20 nm | [yao2012] |

**Safety.** Ion implanters: radiation and high-voltage interlocks; facility training.

| Symptom | Likely cause | Action |
|---|---|---|
| Gaps or doubled sites in the chain | Poisson placement statistics | Not solved: deterministic single-ion placement is open |

**Silicon, for comparison.** Silicon has no counterpart; single-dopant placement (phosphorus in silicon) is done by scanning-tunnelling lithography in research labs.

### X11a · Nanophotonic etch (cavity)

*Evidence: **cryogenic** · after S07 · devices QDL-11 · peak temperature not given by the source · Atlas M12, M16*

**Why.** A small optical cavity speeds up the NV's zero-phonon emission; the published enhancement was measured below 10 K, where the line is narrow.

**Equipment.** Diamond membrane on SiO₂/Si; Electron-beam lithography; RIE for the SiN mask and oxygen RIE for thinning.

| Parameter | Value | Source |
|---|---|---|
| Membrane | 5 µm single-crystal membrane on 2 µm SiO₂/Si, thinned by oxygen RIE to 280 nm | [faraon2011] |
| Mask | 500 nm SiN patterned by e-beam lithography | [faraon2011] |
| Cavity | Microring 4.8 µm diameter, 700 nm wide | [faraon2011] |
| Monolithic alternative | Angled-etch photonic-crystal nanobeam, 400 nm wide, 220 nm period (quality factor simulated only) | [burek2012] |

| Check | Pass criterion | Source |
|---|---|---|
| Cavity quality factor | ≥ 3000 | ADAMAS (3800 and 4300 measured [faraon2011]) |
| Zero-phonon emission enhanced when the cavity is tuned onto the line (below 10 K) | pass / fail | [faraon2011] |

**Safety.** Liquid helium: cryogenic burns and asphyxiation; oxygen monitors. HF for SiO₂ removal: as X09a.

| Symptom | Likely cause | Action |
|---|---|---|
| Low quality factor | Rough sidewalls or a thickness gradient | Smoother mask, thinner uniform membrane |

**Silicon, for comparison.** Silicon microrings are a foundry product; the cavity enhancement of a diamond emitter needs cryogenic operation.

### X13a · Optomechanical resonator fabrication

*Evidence: **proposed** · after S07 · devices QDL-13 · peak temperature not given by the source · Atlas M12, M16*

**Why.** The proposal couples an NV spin to a mechanical oscillator through a magnetic tip, and the oscillator to telecom light in a cavity, to build a room-temperature quantum repeater.

**Equipment.** SiN membrane oscillator with a magnetic tip; High-finesse optical cavity.

| Parameter | Value | Source |
|---|---|---|
| Oscillator | SiN membrane inside the cavity; mechanical quality factor 3 × 10⁹ assumed in the proposal's calculations, against about 10⁹ for current membranes as the paper states | [ji2022] |
| Cavity | Main design: about 60 cm long, finesse 12,000 (the paper also discusses a short, higher-finesse variant) | [ji2022] |
| Spin coupling | Magnetic tip on the membrane, field gradient about 10⁷ T/m | [ji2022] |
| Fabrication | No device fabricated; the diamond part follows T1; the membrane and tip are not specified | [ji2022] |
| Demonstrated diamond resonator (not the proposal's membrane) | Single-crystal diamond microdisks 5.0 to 6.0 µm across and about 940 nm thick, made by quasi-isotropic undercut [khanaliloo2015] (demonstrated): about 400 nm plasma-enhanced CVD (PECVD) Si₃N₄ hard mask, about 250 nm conformal PECVD Si₃N₄ to protect the sidewalls, zero-radio-frequency-power oxygen reactive ion etching (RIE) undercut, mask removed in 49 % hydrofluoric acid (HF) and boiling piranha; intrinsic optical quality factor 6.1 to 6.8 × 10⁴, mechanical quality factor above 9000. Etch powers, times and temperatures are not stated there | [mitchell2016] |
| Etch conditions from the same group's later microdisk paper | Anisotropic oxygen etch at 10 mTorr, 30 standard cubic centimetres per minute (sccm) O₂, inductively coupled plasma 1000 W, radio-frequency power swept from 20 to 100 W at 15 °C; undercut by a zero-bias oxygen quasi-isotropic etch at 250 °C (reported, preprint; times not stated) | [mitchell2019] |

| Check | Pass criterion | Source |
|---|---|---|
| Mechanical quality factor of the membrane | ≥ 3e+09 | [ji2022] (assumed in the proposal) |

**Safety.** High-power lasers in the cavity: Class 3B or 4 controls.

| Symptom | Likely cause | Action |
|---|---|---|
| Quality factor far below the assumption | Clamping and gas damping | Not solved: no fabricated device; measure the membrane's quality factor first |

**Silicon, for comparison.** Silicon nitride membranes are made in silicon foundries; the spin-mechanics interface is diamond-specific.

### X14a · Released diamond nanobeam

*Evidence: **demonstrated** · after S07 · devices QDL-14 · peak temperature 450 °C · Atlas M12, M16*

**Why.** A free-standing diamond cantilever with an NV inside lets the spin feel the beam's strain, so the beam's motion can drive or read the spin at room temperature.

**Equipment.** Diamond plate bonded to oxidized silicon (HSQ) or clamped between fused-quartz slides; ICP-RIE (argon-chlorine thinning, oxygen patterning); Air anneal furnace.

| Parameter | Value | Source |
|---|---|---|
| Starting plate | CVD (100) plates 20 to 40 µm thick | [tao2014] |
| Thinning | Argon-chlorine plasma RIE | [tao2014] |
| Strain-coupling device process | Electronic-grade plates 2 × 2 × 0.02 mm; 30 nm PECVD SiO₂; oxide-bonded to oxidized silicon; Ar/Cl₂ ICP thinning by about 18 µm to 1 to 2 µm; photolithography and O₂ plasma etch; released in buffered HF that removes the 1 µm SiO₂; two rounds of piranha, RCA1 and RCA2 cleans | [ovartchaiyapong2012] |
| Release | Backside etching; 106 of 108 cantilevers survived | [tao2014] |
| Size | 20 to 240 µm long, 8 to 16 µm wide, 80 to 800 nm thick [tao2014]; the strain-coupling device, made by the process above [ovartchaiyapong2012], was 60 µm long, 15 µm wide, about 1 µm thick | [tao2014] [ovartchaiyapong2014] [ovartchaiyapong2012] |
| NV creation | ¹⁴N implant 3 × 10⁹ cm⁻² at 40 keV; 800 °C vacuum anneal for 3 h (as traveler S06 and S07) | [ovartchaiyapong2014] |
| Surface | Air anneal at 450 °C for oxygen termination raised the quality factor more than ten-fold | [tao2014] |
| Angled-etch alternative | Nanobeams up to 85 µm long without a membrane | [burek2012] |

| Check | Pass criterion | Source |
|---|---|---|
| Mechanical quality factor at room temperature in vacuum | ≥ 300000 | [ovartchaiyapong2014] |
| Beam survives release and is free over its length | pass / fail | ADAMAS |

**Safety.** Chlorine plasma: toxic gas controls. HSQ bonding uses HF later for removal: HF training.

| Symptom | Likely cause | Action |
|---|---|---|
| Low quality factor | Surface loss | Oxygen-terminate by the 450 °C air anneal [tao2014] |
| Beam breaks on release | Stress or rinse forces | Critical-point drying; shorter beams |

**Silicon, for comparison.** Silicon MEMS release beams by etching a sacrificial oxide at wafer scale; diamond has no sacrificial layer, so it is thinned or undercut instead.

### X15a · Ferromagnet strip deposition

*Evidence: **proposed · cryogenic** · after S13 · devices QDL-15 · peak temperature not given by the source · Atlas M13*

**Why.** The proposal links two spin qubits about a micrometre apart through the magnons of a ferromagnet placed just above them.

**Equipment.** Deposition of a ferromagnetic film (not specified); E-beam lithography and lift-off.

| Parameter | Value | Source |
|---|---|---|
| Material | Not specified in the model; yttrium iron garnet is named as an example | [trifunovic2013] |
| Geometry | Worked estimate: a disc 20 nm thick, 50 nm radius, with qubits 25 nm below it; qubits about 1 µm apart | [trifunovic2013] |
| Operating temperature | 0.1 K in the proposal (cryogenic) | [trifunovic2013] |
| Deposition process | Not given in [trifunovic2013]; to source. It follows gold, so it must stay below 500 °C (traveler rule 1) | ADAMAS |

| Check | Pass criterion | Source |
|---|---|---|
| Process temperature after gold | ≤ 500 °C | ADAMAS (traveler rule 1) |

**Safety.** Evaporation and sputtering: high voltage and vacuum hazards; facility training.

| Symptom | Likely cause | Action |
|---|---|---|
| No coupling | Film too far from the NV, or magnon gap wrong | Not solved: no fabricated device |

**Silicon, for comparison.** Magnetic tunnel junctions (MRAM) are deposited on silicon wafers in production; a magnon bus for spin qubits is a proposal.

### X17a · Pillar tip etch and cantilever mount

*Evidence: **demonstrated** · after S07 · devices QDL-17 · peak temperature not given by the source · Atlas M12, M16, M21, M24*

**Why.** An NV center near the end of a diamond pillar, scanned over a sample like an AFM tip, images magnetic fields with nanometre resolution at room temperature.

**Equipment.** Electronic-grade plate; ICP-RIE (argon-chlorine and oxygen) for back-thinning and pillars; Electron-beam lithography; Focused ion beam with tungsten deposition; Tuning-fork AFM head.

| Parameter | Value | Source |
|---|---|---|
| Plate | Electronic grade, 50 µm thick, back-thinned to about 3 µm by RIE (argon-chlorine and oxygen) | [maletinsky2012] |
| NV creation | Nitrogen implant 6 keV, 3 × 10¹¹ cm⁻², 800 °C for 2 h; NVs about 10 nm deep (as traveler S06 and S07) | [maletinsky2012] |
| Pillars | About 200 nm diameter, about 1 µm long, by e-beam lithography and RIE | [maletinsky2012] |
| Mount | A diamond platform fused to a quartz tip of a tuning-fork AFM by tungsten deposition, then cut free with a focused ion beam | [maletinsky2012] |

| Check | Pass criterion | Source |
|---|---|---|
| Photon count rate from the tip NV | ≥ 100000 counts/s | ADAMAS (above 3 × 10⁵ reported, with excitation as low as 20 µW [maletinsky2012]) |
| Echo coherence time T₂ of the tip NV | ≥ 10 µs | ADAMAS (33 µs reported [maletinsky2012]) |

**Safety.** Chlorine plasma: toxic gas controls. 532 nm laser: Class 3B or 4 controls.

| Symptom | Likely cause | Action |
|---|---|---|
| Tip NV too deep or too shallow | Implant energy | Adjust energy; shallow NVs lose coherence |

**Silicon, for comparison.** Silicon AFM tips are made in batch on wafers; a single-spin tip is diamond-specific.

### X20a · Nanodiamond milling and surface treatment

*Evidence: **demonstrated** · after S07 · devices QDL-20 · peak temperature not given by the source · Atlas M31*

**Why.** Nanodiamonds with many NV centers go where a plate cannot, such as inside a living cell, and read out temperature optically.

**Equipment.** Commercial NV nanodiamonds; Confocal ODMR setup.

| Parameter | Value | Source |
|---|---|---|
| Material | Single-crystal nanodiamonds with about 500 NV centers each, bought from Adámas Nanotechnologies | [kucsko2013] |
| Size | Not stated in the arXiv text and Methods of [kucsko2013], which have no separate supplement; the 100 nm figure there is the gold nanoparticles and the 200 nm figure the spatial resolution | [kucsko2013] |
| Supplier's current nanodiamonds (company statement) | Sizes 10 to 13 nm, 20 to 40 nm and 50 to 300 nm; 100 and 140 nm particles at 1.5 or 3 ppm NV, about 300 NV per 100 nm particle at 3 ppm; carboxylic-acid, amine and other surfaces. Which of these [kucsko2013] used is not stated | [adamasfnd2026] |
| Milling and surface treatment | Not described: the nanodiamonds were bought, and the only surface treatment in [kucsko2013] is an aminosilane coating on the silicon nanowires used to deliver them; to source a milling process | [kucsko2013] |

| Check | Pass criterion | Source |
|---|---|---|
| Temperature accuracy of one nanodiamond | ≤ 100 mK | ADAMAS (44 ± 10 mK reported [kucsko2013]) |

**Safety.** Nanoparticle powders: avoid inhalation; handle in suspension. Biological samples: the institution's biosafety rules.

| Symptom | Likely cause | Action |
|---|---|---|
| Broad ODMR lines | Strain and surface spins in small particles | Larger particles or surface treatment |

**Silicon, for comparison.** Silicon has no counterpart; quantum-dot nanoparticles are the nearest optical probes.

### X25a · Cavity assembly (sapphire or dielectric resonator)

*Evidence: **demonstrated** · after S07 · devices QDL-25 · peak temperature not given by the source · Atlas M38, M41*

**Why.** Optically pumped NV centers in a high-quality microwave resonator amplify microwaves: a continuous-wave maser at room temperature.

**Equipment.** Hollow single-crystal sapphire resonator in a copper cavity; Electromagnet or permanent magnet near 0.43 T; 532 nm continuous-wave laser of hundreds of mW.

| Parameter | Value | Source |
|---|---|---|
| Resonator | Sapphire ring 10 mm outer, 5.1 mm inner diameter, 6.5 mm tall; TE01δ mode at 9.22 GHz; quality factor 55,000 unloaded, 30,000 loaded | [breeze2018] |
| Diamond | CVD type IIa, 1 ppm nitrogen, laser-cut to 2.1 × 2.1 × 2.6 mm³ with {100} faces, cleaned in nitric acid for 48 h; electron-irradiated and annealed by Element Six (energy, dose and anneal not stated in the paper or its arXiv version); 0.072 ppm NV⁻ and about 0.2 ppm NV⁰ plus NV⁻ | [breeze2018] |
| Irradiation stated by a later room-temperature maser amplifier | 3 MeV electrons at a fluence of 1 × 10¹⁸ cm⁻², then annealed (anneal temperature and time not stated); about 3 ppm NV⁻ (reported, preprint; a different diamond from the one above) | [day2024] |
| Field | About 429.8 mT along an NV axis | [breeze2018] |
| Pump | 532 nm continuous wave, 400 mW; threshold predicted at about 210 mW; heats the sample by about 35 °C | [breeze2018] |

| Check | Pass criterion | Source |
|---|---|---|
| Loaded resonator quality factor | ≥ 30000 | [breeze2018] |
| Maser threshold pump power | ≤ 400 mW | ADAMAS (threshold predicted at about 210 mW [breeze2018]) |

**Safety.** Class 4 laser (hundreds of mW): interlocked enclosure and laser training. Strong magnet: pacemakers, tools and pinch hazards.

| Symptom | Likely cause | Action |
|---|---|---|
| No maser oscillation | Loaded quality factor or NV density too low | Re-seat the diamond, raise NV density, check field alignment |

**Silicon, for comparison.** Silicon has no room-temperature maser; microwave amplifiers use transistors.

### X27a · CMOS die from a multi-project wafer (MPW) shuttle

*Evidence: **demonstrated** · after S19 · devices QDL-27 · peak temperature not given by the source · Atlas M00, M29*

**Why.** A CMOS chip under the diamond delivers the microwaves, filters out the green pump and detects the red light, shrinking the sensor to one die.

**Equipment.** CMOS design tools (open or commercial); MPW shuttle (prices in the Machines and Facilities Atlas); Microscope for pick-and-place.

| Parameter | Value | Source |
|---|---|---|
| Process and die | TSMC 65 nm LP; inductor, filter and photodiode stacked in a 200 × 200 µm footprint; total chip area 0.8 × 0.5 mm² including bond pads (published version; not in the arXiv text) | [kim2019cmos] |
| On-chip parts | Three-turn microwave loop in Metal 9; grating filter in Metal 8 absorbing about 95 % of the green; photodiode 0.23 A/W | [kim2019cmos] |
| Diamond | CVD, electron-irradiated 1 × 10¹⁸ cm⁻² at 1 MeV and annealed 2 h at 850 °C; about 0.01 ppm NV | [kim2019cmos] |
| Attach | Picked and placed on the chip under a microscope, with immersion oil at the interface to hold it and reduce index mismatch (published version; not in the arXiv text) | [kim2019cmos] |
| Operation | 532 nm, 500 mW; 6.27 mT bias | [kim2019cmos] |

| Check | Pass criterion | Source |
|---|---|---|
| ODMR seen on the on-chip photodiode | pass / fail | [kim2019cmos] |
| Attach temperature, after gold | ≤ 500 °C | ADAMAS (traveler rule 1) |
| Magnetic sensitivity | ≤ 64.2 µT/√Hz | ADAMAS (twice the 32.1 reported [kim2019cmos]) |

**Safety.** Class 4 laser at 500 mW: interlocked enclosure and laser training.

| Symptom | Likely cause | Action |
|---|---|---|
| Pump light swamps the photodiode | Filter layer mis-drawn or the diamond overhangs it | Check the metal grating in layout review; align the diamond |

**Silicon, for comparison.** This step is silicon: the control and readout die is an ordinary CMOS chip.

