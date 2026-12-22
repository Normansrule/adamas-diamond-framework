"""Tapeout track: what a diamond NV-center quantum circuit "tapeout" would really take, and the piece that can be
taped out now, a silicon CMOS (complementary metal-oxide-semiconductor) readout and control chip for NV
(nitrogen-vacancy) centers.

A silicon chip is taped out by sending a layout made with a foundry's process design kit (PDK) to a multi-project
wafer (MPW) shuttle. Diamond quantum circuits have no such route today: there is no diamond PDK or shuttle in the
references, so the diamond side is a custom run through the ADAMAS traveler. The silicon half of the stack is the
achievable piece. Every number here is quoted from a source in references/*.psv or computed from those quotes;
design choices are labeled as ADAMAS choices.

    python -m adamas.tapeout          writes docs/build/TAPEOUT.md
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

from . import atlas_prices

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs" / "build" / "TAPEOUT.md"

# ------------------------------------------------------------------ quoted facts (each with the key it is read from)
# Demonstrated CMOS-integrated NV chips. Both run at room temperature with the green laser off chip.
KIM = {"ref": "kim2019cmos", "node_nm": 65, "mw_ghz": (2.6, 3.1), "stack_um": (200, 200), "sens": "32.1 µT/√Hz",
       "blocks": "ring voltage-controlled oscillator, loop inductor with shunt capacitors, metal-dielectric grating filter in metal 8, P+/n-well/p-substrate photodiode"}
IBRAHIM = {"ref": "ibrahim2021", "node_nm": 65, "mw_ghz": 2.87, "sens": "245 nT/√Hz", "power_mw": 40, "area_mm2": 1.5,
           "blocks": "phase-locked loop (PLL) with a ring-oscillator array, array of current-driven wires, plasmonic and diffractive gratings, n-well/p-substrate photodiode",
           "note": "continuous-wave with frequency modulation; pulsed operation is named as future work; the lock-in amplifier is off chip"}
LI = {"ref": "li2024", "node_nm": 180, "channels": 1024, "temp_k": 4,
      "note": "tin-vacancy (SnV) centers in diamond micro-chiplets on a CMOS chip that supplies tuning voltages; detectors off chip"}
TT = {"ref": "tinytapeoutspecs2026", "analog_pins_max": 6, "out_mhz_max": 33, "clock_mhz_max": 66,
      "tile_um": {"1x2": (160, 225), "2x2": (334, 225)}, "pdks": ("sky130A", "ihp-sg13g2", "gfmcu180D")}
_T = atlas_prices.SOURCED["M29"][0]   # Tiny Tapeout prices, read from the Atlas entry and its note
_m = re.search(r"at least (two) tiles \((\d+) EUR\) plus (\d+) EUR per analog pin for the first two and (\d+) EUR per pin", _T[5])
TT_PRICE = {"ref": _T[0], "tile_eur": _T[4]["per tile"], "min_tiles_analog": int(_m[2]) // _T[4]["per tile"],
            "pin_eur_first2": int(_m[3]), "pin_eur_after": int(_m[4])}
_X = atlas_prices.SOURCED["M29"][1]   # read from the Atlas so the price lives in one place
XH018 = {"ref": _X[0], "eur_per_mm2": (min(_X[4].values()), max(_X[4].values())), "min_mm2": atlas_prices.XH018_MIN_MM2}
DIAMOND_PLATE = {"ref": "e6elsc2026", "n_ppb_max": 5, "sizes_mm": "2 × 2, 4 × 4 and 4.5 × 4.5 mm (first generation) up to 6.5 mm", "thickness_mm": 0.5}

LABELS = ("demonstrated", "reported", "simulated", "proposed", "cryogenic")
ACCESS = {"buy": "can be bought", "shuttle": "multi-project wafer shuttle", "service": "custom service, per project",
          "facility": "shared cleanroom, hourly rates", "planned": "announced, not operating", "none": "no service in the references"}

# ------------------------------------------------------------------ what a diamond quantum-circuit tapeout takes
NEEDS = [
    {"id": "T1", "need": "Starting material",
     "silicon": "Wafers are standard; on a shuttle the foundry supplies them.",
     "diamond": f"Electronic-grade CVD (chemical vapor deposition) single-crystal plates with nitrogen below {DIAMOND_PLATE['n_ppb_max']} ppb (parts per billion), "
                f"sold in sizes of {DIAMOND_PLATE['sizes_mm']} [e6elsc2026]; priced in the Atlas (M52). Isotopically enriched ¹²C layers, which lengthen coherence, "
                "are grown in research laboratories [balasubramanian2009] [teraji2015] and are not priced on the store page.",
     "access": "buy", "label": "demonstrated", "refs": ["e6elsc2026", "e6cvd2026", "balasubramanian2009", "teraji2015"], "adamas": ["S01", "S03", "M52"]},
    {"id": "T2", "need": "Process design kit",
     "silicon": f"Open PDKs ({', '.join(TT['pdks'])}) on public shuttles [tinytapeoutspecs2026], with open layout flows [shalan2020] [ajayi2019].",
     "diamond": "No foundry PDK for diamond quantum devices is in the references. A planned diamond chip fab describes multi-project wafers with a PDK [tno2026]. "
                "ADAMAS PDK-0 is a design kit for diamond logic built from models, not from a running line.",
     "access": "planned", "label": "simulated", "refs": ["tno2026", "tinytapeoutspecs2026", "shalan2020", "ajayi2019"], "adamas": ["PDK-0"]},
    {"id": "T3", "need": "Foundry access",
     "silicon": "Shuttles with published prices: a Tiny Tapeout tile [tinytapeout2026] or a EUROPRACTICE run [europractice2026] (costs below).",
     "diamond": "No operating multi-project wafer service for diamond color-center devices was found. Customized synthetic diamond and processing "
                "for quantum technology is offered as a service per project [fraunhoferiaf2026], or done in a shared "
                "cleanroom at hourly rates following the ADAMAS traveler.",
     "access": "service", "label": "reported", "refs": ["fraunhoferiaf2026", "tno2026", "tinytapeout2026", "europractice2026", "wnf2026"], "adamas": ["S01–S19"]},
    {"id": "T4", "need": "Placing the qubits",
     "silicon": "Not applicable: silicon logic has no qubit step.",
     "diamond": "NV centers are made by nitrogen implantation and an anneal [pezzagna2010], through nanoscale apertures for placement [pezzagna2010small], or by nitrogen "
                "delta-doping during growth [ohno2012]. Placing single NVs close enough to couple stays a yield problem (see the Device Library).",
     "access": "facility", "label": "demonstrated", "refs": ["pezzagna2010", "pezzagna2010small", "ohno2012"], "adamas": ["S06", "S07"]},
    {"id": "T5", "need": "Readout and control electronics",
     "silicon": "Silicon makes them; this is the achievable piece below.",
     "diamond": f"Shown at room temperature on {KIM['node_nm']} nm CMOS: on-chip microwave generation at {KIM['mw_ghz'][0]} to {KIM['mw_ghz'][1]} GHz, "
                f"a green-light filter and a photodiode stacked in {KIM['stack_um'][0]} µm × {KIM['stack_um'][1]} µm, sensitivity {KIM['sens']} [kim2019cmos]; "
                f"a PLL at {IBRAHIM['mw_ghz']} GHz with a wire array for uniform drive, {IBRAHIM['sens']} at {IBRAHIM['power_mw']} mW [ibrahim2021]. "
                "Both are magnetometers run in continuous wave; pulsed qubit control from the chip is not yet shown. The laser stays off chip.",
     "access": "shuttle", "label": "demonstrated", "refs": ["kim2019cmos", "ibrahim2021"], "adamas": ["QDL-27", "M29"]},
    {"id": "T6", "need": "Joining diamond and silicon",
     "silicon": "Not applicable.",
     "diamond": f"Room-temperature NV chips place the diamond on top of the CMOS die [kim2019cmos]. Cryogenic only: the largest integration, {LI['channels']} "
                f"channels of diamond micro-chiplets on {LI['node_nm']} nm CMOS, ran at {LI['temp_k']} K with tin-vacancy centers, and its detectors were off chip [li2024].",
     "access": "facility", "label": "demonstrated", "refs": ["kim2019cmos", "li2024"], "adamas": ["S19", "M26", "M28"]},
    {"id": "T7", "need": "Test",
     "silicon": "Probe stations and test boards.",
     "diamond": "Optically detected magnetic resonance (ODMR) [gruber1997] on the bench, read by a lock-in amplifier [srs2026]: the A1 kit and the "
                "build program's P1 and P6 phases.",
     "access": "buy", "label": "demonstrated", "refs": ["gruber1997", "srs2026"], "adamas": ["A1", "P1", "P6", "M55"]},
]

# ------------------------------------------------------------------ the achievable piece: a CMOS readout and control chip
OPTIONS = {
    "A": {"name": "Tiny Tapeout analog (sky130A)", "ref": "tinytapeoutspecs2026", "price_ref": "tinytapeout2026", "label": "proposed",
          "why": f"Cheapest route. The digital pads drive at most {TT['out_mhz_max']} MHz and the clock stays at or below about {TT['clock_mhz_max']} MHz "
                 f"[tinytapeoutspecs2026], so the {IBRAHIM['mw_ghz']} GHz drive cannot be made on this chip; ADAMAS keeps it on the existing synthesizer "
                 "board (adamas.hw.adf4351) and a loop antenna, not through the chip's pins."},
    "B": {"name": "EUROPRACTICE X-FAB XH018 (0.18 µm)", "ref": "europractice2026", "price_ref": "europractice2026", "label": "proposed",
          "why": "A full readout and control chip with its own microwave source, as in the demonstrated chips. Those were made in 65 nm; "
                 "a 0.18 µm version is an ADAMAS proposal, not yet shown.",
          "caveat": "Lower bound: the price is the basic 4-metal offering (optional modules cost extra), the low end is the discount for eligible "
                    "EUROPRACTICE members, and the 65 nm die area is an assumption for a 0.18 µm design (the 10 mm² minimum covers it either way)."},
}
BLOCKS = [  # (id, block, what it does, demonstrated on chip by, on chip in option A, in option B, label of the A/B design)
    ("photodiode", "Photodiode", "Turns the NV's red fluorescence into current.", ["kim2019cmos", "ibrahim2021"], True, True, "proposed"),
    ("frontend", "Transimpedance front end", "Turns the photocurrent into a voltage the sequencer and an off-chip lock-in or converter can use.", [], True, True, "proposed"),
    ("sequencer", "Pulse sequencer", "Times the laser gate, the microwave gate and the counting windows of a pulse sequence.", [], True, True, "proposed"),
    ("filter", "Green-light filter", "Blocks the green pump light above the photodiode with a grating in the top metal.", ["kim2019cmos", "ibrahim2021"], False, True, "proposed"),
    ("mwsource", "Microwave source", f"Makes the {KIM['mw_ghz'][0]} to {KIM['mw_ghz'][1]} GHz drive (oscillator or phase-locked loop).", ["kim2019cmos", "ibrahim2021"], False, True, "proposed"),
    ("mwdrive", "Microwave delivery", "Carries the drive current next to the diamond (loop or wire array).", ["kim2019cmos", "ibrahim2021"], False, True, "proposed"),
    ("laser", "Green laser", "Pumps and resets the NVs.", [], False, False, "demonstrated"),
]
OFF_CHIP = {"filter": "an off-chip long-pass filter", "mwsource": "the ADF4351 synthesizer board", "mwdrive": "a loop antenna on the board",
            "laser": "a 532 nm laser module (off chip in both demonstrated chips [kim2019cmos] [ibrahim2021])"}

DESIGNED = {"sequencer": "Verilog design simulated against a Python model (adamas.nvseq, docs/build/NVSEQ.md)"}

# ADAMAS design choices for option A (labeled; not from a source)
A_SIZE = "2x2"          # the smallest listed analog size that fits the 200 µm × 200 µm stack of [kim2019cmos]
A_ANALOG_PINS = 2       # photodiode or front-end output, and a bias input


def tt_tiles(size: str) -> int:
    """Tiles in a Tiny Tapeout project size written columns x rows (for example 2x2 = 4)."""
    w, h = (int(x) for x in size.split("x"))
    return w * h


def tt_cost_eur(size: str, analog_pins: int) -> int:
    """Shuttle fee in EUR for an analog Tiny Tapeout project [tinytapeout2026]: 70 EUR per tile, at least two tiles,
    40 EUR for each of the first two analog pins and 100 EUR for each pin after that."""
    if not 0 <= analog_pins <= TT["analog_pins_max"]:
        raise ValueError(f"Tiny Tapeout allows 0 to {TT['analog_pins_max']} analog pins")
    tiles = max(tt_tiles(size), TT_PRICE["min_tiles_analog"])
    pins = min(analog_pins, 2) * TT_PRICE["pin_eur_first2"] + max(0, analog_pins - 2) * TT_PRICE["pin_eur_after"]
    return tiles * TT_PRICE["tile_eur"] + pins


def fits(size: str, w_um: float, h_um: float) -> bool:
    W, H = TT["tile_um"][size]
    return (w_um <= W and h_um <= H) or (h_um <= W and w_um <= H)


def smallest_fit(w_um: float, h_um: float) -> str | None:
    for s in sorted(TT["tile_um"], key=lambda k: TT["tile_um"][k][0] * TT["tile_um"][k][1]):
        if fits(s, w_um, h_um):
            return s
    return None


def xh018_cost_eur(area_mm2: float) -> tuple[int, int]:
    """EUROPRACTICE X-FAB XH018 fee range in EUR (discounted, standard) [europractice2026]: area rounded up to the
    next mm², with a minimum charge of 10 mm²."""
    billed = max(math.ceil(area_mm2), XH018["min_mm2"])
    lo, hi = XH018["eur_per_mm2"]
    return billed * lo, billed * hi


def sequencer_step_ns() -> float:
    """Shortest timing step of a sequencer clocked at the Tiny Tapeout maximum clock."""
    return 1e3 / TT["clock_mhz_max"]


def plan() -> dict:
    """The computed facts of the two options."""
    stack = KIM["stack_um"]
    size = smallest_fit(*stack)
    a = {"size": A_SIZE, "tiles": tt_tiles(A_SIZE), "analog_pins": A_ANALOG_PINS, "fee_eur": tt_cost_eur(A_SIZE, A_ANALOG_PINS),
         "smallest_fit_for_kim_stack": size, "fits_1x2": fits("1x2", *stack), "step_ns": round(sequencer_step_ns(), 1)}
    b_lo, b_hi = xh018_cost_eur(IBRAHIM["area_mm2"])
    b = {"area_mm2": IBRAHIM["area_mm2"], "billed_mm2": max(math.ceil(IBRAHIM["area_mm2"]), XH018["min_mm2"]), "fee_eur": (b_lo, b_hi)}
    return {"A": a, "B": b}


def bom() -> list[dict]:
    """First build of option A: shuttle fee (computed) and parts priced in the Atlas, each in its own currency."""
    p = plan()["A"]
    rows = [{"item": f"Tiny Tapeout analog project, {p['size']} ({p['tiles']} tiles), {p['analog_pins']} analog pins", "currency": "EUR",
             "price": p["fee_eur"], "source": "tinytapeout2026", "note": "shuttle inclusion only, not the board or shipping"}]
    for (key, name, cur, unit, prices, note) in atlas_prices.SOURCED["M52"][:1]:
        rows.append({"item": name, "currency": cur, "price": max(prices.values()), "source": key, "note": "list price; electronic grade"})
    for (key, name, cur, unit, prices, note) in atlas_prices.SOURCED["M55"][:1]:
        rows.append({"item": name, "currency": cur, "price": max(prices.values()), "source": key, "note": "price from; bench demodulation until the chip has its own"})
    return rows


def blocks() -> list[dict]:
    out = []
    for bid, name, what, refs, on_a, on_b, label in BLOCKS:
        out.append({"id": bid, "name": name, "what": what, "refs": refs, "on_chip": {"A": on_a, "B": on_b}, "label": label,
                    "off_chip": OFF_CHIP.get(bid, ""), "design": DESIGNED.get(bid, "")})
    return out


def to_json() -> dict:
    return {"needs": NEEDS, "access": ACCESS, "options": OPTIONS, "blocks": blocks(), "plan": plan(), "bom": bom(),
            "chips": {"kim": KIM, "ibrahim": IBRAHIM, "li": LI}, "tt": {k: (list(v) if isinstance(v, tuple) else v) for k, v in TT.items()},
            "verdict": VERDICT}


VERDICT = ("A diamond NV quantum circuit cannot be taped out the way a silicon chip is: the references hold no diamond PDK and no diamond "
           "shuttle, so the diamond half is a custom process run (the ADAMAS traveler) in a shared cleanroom or through a custom service. "
           "The silicon half can be taped out now. CMOS chips that drive and read NV centers at room temperature are demonstrated; a cheaper "
           "first version that keeps the microwave source off chip, an ADAMAS proposal, would fit a public shuttle.")


def document() -> str:
    p = plan()
    L = ["# Tapeout track: from a diamond quantum circuit to the chip you can make now", "",
         "_Generated from `adamas/tapeout.py` (`adamas build docs`); every number is quoted from a cited source or computed from those quotes._", "",
         f"**Answer.** {VERDICT}", "",
         "## What a diamond quantum-circuit tapeout takes", "",
         "| Need | Silicon CMOS today | Diamond NV circuit today | Access | Label | ADAMAS |", "|---|---|---|---|---|---|"]
    for n in NEEDS:
        L.append(f"| {n['id']} {n['need']} | {n['silicon']} | {n['diamond']} | {ACCESS[n['access']]} | {n['label']} | {', '.join(n['adamas'])} |")
    L += ["", "Labels say how far the diamond column has got: demonstrated (shown at room temperature), reported (a service or page states it), "
              "simulated (models only), cryogenic (shown only when cold).", "",
          "## The achievable piece: a CMOS readout and control chip", "",
          "| Block | What it does | Shown on chip by | Option A | Option B |", "|---|---|---|---|---|"]
    for b in blocks():
        refs = " ".join(f"[{r}]" for r in b["refs"]) or "not shown on an NV chip"
        on = lambda k: "on chip (proposed)" if b["on_chip"][k] else f"off chip: {b['off_chip']}"
        what = b["what"] + (f" Design: {b['design']}." if b["design"] else "")
        L.append(f"| {b['name']} | {what} | {refs} | {on('A')} | {on('B')} |")
    a, b = p["A"], p["B"]
    L += ["", f"**Option A, {OPTIONS['A']['name']}.** {OPTIONS['A']['why']} "
              f"The {KIM['stack_um'][0]} µm × {KIM['stack_um'][1]} µm stack of [kim2019cmos] does not fit the 1x2 analog size "
              f"({TT['tile_um']['1x2'][0]} × {TT['tile_um']['1x2'][1]} µm) and fits {a['smallest_fit_for_kim_stack']} "
              f"({TT['tile_um']['2x2'][0]} × {TT['tile_um']['2x2'][1]} µm) [tinytapeoutspecs2026]; ADAMAS chooses 2x2 so the photodiode can match that stack. With {a['analog_pins']} analog pins (an ADAMAS choice) "
              f"the shuttle fee is **{a['fee_eur']} EUR** (computed from [tinytapeout2026]). A sequencer at the maximum clock steps in {a['step_ns']} ns.", "",
          f"**Option B, {OPTIONS['B']['name']}.** {OPTIONS['B']['why']} A die the size of [ibrahim2021] ({b['area_mm2']} mm²) is billed at the "
          f"{XH018['min_mm2']} mm² minimum: **{b['fee_eur'][0]:,} to {b['fee_eur'][1]:,} EUR** (computed from [europractice2026]). {OPTIONS['B']['caveat']}", "",
          "## First build of option A (priced parts)", "", "| Item | Price | Source | Note |", "|---|---|---|---|"]
    for r in bom():
        L.append(f"| {r['item']} | {r['price']:,} {r['currency']} | [{r['source']}] | {r['note']} |")
    L += ["", "Currencies are kept apart; nothing is converted or added across currencies. Design, board, bonding and laser are not priced here.", "",
          "## What stays open", "",
          "- Pulsed qubit control from a CMOS chip: both demonstrated chips ran continuous-wave magnetometry [kim2019cmos] [ibrahim2021].",
          "- A diamond process design kit and shuttle: announced as planned [tno2026], not operating in the references.",
          "- The largest diamond-on-CMOS integration is cryogenic and uses tin-vacancy centers [li2024]; a room-temperature NV array on CMOS is not shown.",
          "- The silicon probabilistic-bit (p-bit) chip is a separate project and is not part of this track.", "",
          "Sources: " + " ".join(f"[{k}]" for k in sorted({r for n in NEEDS for r in n["refs"]} | {"kim2019cmos", "ibrahim2021", "li2024", "tinytapeoutspecs2026"}))]
    return "\n".join(L) + "\n"


GOLDEN = ROOT / "web" / "tests" / "tapeout_golden.json"


def write(path: Path = DOC) -> Path:
    path.write_text(document(), encoding="utf-8")
    GOLDEN.write_text(json.dumps(to_json(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return path


if __name__ == "__main__":
    print("wrote", write())
    print(json.dumps(plan(), indent=1))
