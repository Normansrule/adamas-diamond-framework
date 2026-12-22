# Tapeout track: from a diamond quantum circuit to the chip you can make now

_Generated from `adamas/tapeout.py` (`adamas build docs`); every number is quoted from a cited source or computed from those quotes._

**Answer.** A diamond NV quantum circuit cannot be taped out the way a silicon chip is: the references hold no diamond PDK and no diamond shuttle, so the diamond half is a custom process run (the ADAMAS traveler) in a shared cleanroom or through a custom service. The silicon half can be taped out now. CMOS chips that drive and read NV centers at room temperature are demonstrated; a cheaper first version that keeps the microwave source off chip, an ADAMAS proposal, would fit a public shuttle.

## What a diamond quantum-circuit tapeout takes

| Need | Silicon CMOS today | Diamond NV circuit today | Access | Label | ADAMAS |
|---|---|---|---|---|---|
| T1 Starting material | Wafers are standard; on a shuttle the foundry supplies them. | Electronic-grade CVD (chemical vapor deposition) single-crystal plates with nitrogen below 5 ppb (parts per billion), sold in sizes of 2 × 2, 4 × 4 and 4.5 × 4.5 mm (first generation) up to 6.5 mm [e6elsc2026]; priced in the Atlas (M52). Isotopically enriched ¹²C layers, which lengthen coherence, are grown in research laboratories [balasubramanian2009] [teraji2015] and are not priced on the store page. | can be bought | demonstrated | S01, S03, M52 |
| T2 Process design kit | Open PDKs (sky130A, ihp-sg13g2, gfmcu180D) on public shuttles [tinytapeoutspecs2026], with open layout flows [shalan2020] [ajayi2019]. | No foundry PDK for diamond quantum devices is in the references. A planned diamond chip fab describes multi-project wafers with a PDK [tno2026]. ADAMAS PDK-0 is a design kit for diamond logic built from models, not from a running line. | announced, not operating | simulated | PDK-0 |
| T3 Foundry access | Shuttles with published prices: a Tiny Tapeout tile [tinytapeout2026] or a EUROPRACTICE run [europractice2026] (costs below). | No operating multi-project wafer service for diamond color-center devices was found. Customized synthetic diamond and processing for quantum technology is offered as a service per project [fraunhoferiaf2026], or done in a shared cleanroom at hourly rates following the ADAMAS traveler. | custom service, per project | reported | S01–S19 |
| T4 Placing the qubits | Not applicable: silicon logic has no qubit step. | NV centers are made by nitrogen implantation and an anneal [pezzagna2010], through nanoscale apertures for placement [pezzagna2010small], or by nitrogen delta-doping during growth [ohno2012]. Placing single NVs close enough to couple stays a yield problem (see the Device Library). | shared cleanroom, hourly rates | demonstrated | S06, S07 |
| T5 Readout and control electronics | Silicon makes them; this is the achievable piece below. | Shown at room temperature on 65 nm CMOS: on-chip microwave generation at 2.6 to 3.1 GHz, a green-light filter and a photodiode stacked in 200 µm × 200 µm, sensitivity 32.1 µT/√Hz [kim2019cmos]; a PLL at 2.87 GHz with a wire array for uniform drive, 245 nT/√Hz at 40 mW [ibrahim2021]. Both are magnetometers run in continuous wave; pulsed qubit control from the chip is not yet shown. The laser stays off chip. | multi-project wafer shuttle | demonstrated | QDL-27, M29 |
| T6 Joining diamond and silicon | Not applicable. | Room-temperature NV chips place the diamond on top of the CMOS die [kim2019cmos]. Cryogenic only: the largest integration, 1024 channels of diamond micro-chiplets on 180 nm CMOS, ran at 4 K with tin-vacancy centers, and its detectors were off chip [li2024]. | shared cleanroom, hourly rates | demonstrated | S19, M26, M28 |
| T7 Test | Probe stations and test boards. | Optically detected magnetic resonance (ODMR) [gruber1997] on the bench, read by a lock-in amplifier [srs2026]: the A1 kit and the build program's P1 and P6 phases. | can be bought | demonstrated | A1, P1, P6, M55 |

Labels say how far the diamond column has got: demonstrated (shown at room temperature), reported (a service or page states it), simulated (models only), cryogenic (shown only when cold).

## The achievable piece: a CMOS readout and control chip

| Block | What it does | Shown on chip by | Option A | Option B |
|---|---|---|---|---|
| Photodiode | Turns the NV's red fluorescence into current. | [kim2019cmos] [ibrahim2021] | on chip (proposed) | on chip (proposed) |
| Transimpedance front end | Turns the photocurrent into a voltage the sequencer and an off-chip lock-in or converter can use. | not shown on an NV chip | on chip (proposed) | on chip (proposed) |
| Pulse sequencer | Times the laser gate, the microwave gate and the counting windows of a pulse sequence. Design: Verilog design simulated against a Python model (adamas.nvseq, docs/build/NVSEQ.md). | not shown on an NV chip | on chip (proposed) | on chip (proposed) |
| Green-light filter | Blocks the green pump light above the photodiode with a grating in the top metal. | [kim2019cmos] [ibrahim2021] | off chip: an off-chip long-pass filter | on chip (proposed) |
| Microwave source | Makes the 2.6 to 3.1 GHz drive (oscillator or phase-locked loop). | [kim2019cmos] [ibrahim2021] | off chip: the ADF4351 synthesizer board | on chip (proposed) |
| Microwave delivery | Carries the drive current next to the diamond (loop or wire array). | [kim2019cmos] [ibrahim2021] | off chip: a loop antenna on the board | on chip (proposed) |
| Green laser | Pumps and resets the NVs. | not shown on an NV chip | off chip: a 532 nm laser module (off chip in both demonstrated chips [kim2019cmos] [ibrahim2021]) | off chip: a 532 nm laser module (off chip in both demonstrated chips [kim2019cmos] [ibrahim2021]) |

**Option A, Tiny Tapeout analog (sky130A).** Cheapest route. The digital pads drive at most 33 MHz and the clock stays at or below about 66 MHz [tinytapeoutspecs2026], so the 2.87 GHz drive cannot be made on this chip; ADAMAS keeps it on the existing synthesizer board (adamas.hw.adf4351) and a loop antenna, not through the chip's pins. The 200 µm × 200 µm stack of [kim2019cmos] does not fit the 1x2 analog size (160 × 225 µm) and fits 2x2 (334 × 225 µm) [tinytapeoutspecs2026]; ADAMAS chooses 2x2 so the photodiode can match that stack. With 2 analog pins (an ADAMAS choice) the shuttle fee is **360 EUR** (computed from [tinytapeout2026]). A sequencer at the maximum clock steps in 15.2 ns.

**Option B, EUROPRACTICE X-FAB XH018 (0.18 µm).** A full readout and control chip with its own microwave source, as in the demonstrated chips. Those were made in 65 nm; a 0.18 µm version is an ADAMAS proposal, not yet shown. A die the size of [ibrahim2021] (1.5 mm²) is billed at the 10 mm² minimum: **10,800 to 11,260 EUR** (computed from [europractice2026]). Lower bound: the price is the basic 4-metal offering (optional modules cost extra), the low end is the discount for eligible EUROPRACTICE members, and the 65 nm die area is an assumption for a 0.18 µm design (the 10 mm² minimum covers it either way).

## First build of option A (priced parts)

| Item | Price | Source | Note |
|---|---|---|---|
| Tiny Tapeout analog project, 2x2 (4 tiles), 2 analog pins | 360 EUR | [tinytapeout2026] | shuttle inclusion only, not the board or shipping |
| EL SC plate 2.0 × 2.0 × 0.5 mm (145-500-0385) | 865 USD | [e6cvd2026] | list price; electronic grade |
| SR860 500 kHz lock-in amplifier | 6,495 USD | [srs2026] | price from; bench demodulation until the chip has its own |

Currencies are kept apart; nothing is converted or added across currencies. Design, board, bonding and laser are not priced here.

## What stays open

- Pulsed qubit control from a CMOS chip: both demonstrated chips ran continuous-wave magnetometry [kim2019cmos] [ibrahim2021].
- A diamond process design kit and shuttle: announced as planned [tno2026], not operating in the references.
- The largest diamond-on-CMOS integration is cryogenic and uses tin-vacancy centers [li2024]; a room-temperature NV array on CMOS is not shown.
- The silicon probabilistic-bit (p-bit) chip is a separate project and is not part of this track.

Sources: [ajayi2019] [balasubramanian2009] [e6cvd2026] [e6elsc2026] [europractice2026] [fraunhoferiaf2026] [gruber1997] [ibrahim2021] [kim2019cmos] [li2024] [ohno2012] [pezzagna2010] [pezzagna2010small] [shalan2020] [srs2026] [teraji2015] [tinytapeout2026] [tinytapeoutspecs2026] [tno2026] [wnf2026]
