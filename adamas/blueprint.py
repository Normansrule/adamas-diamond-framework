"""Blueprint: a technical-drawing schematic of the full ADAMAS qubit tile (v0.56.0).

Two sheets in blueprint style, both generated from the geometry below and checked by tests/test_blueprint.py:

* Sheet 1, the system schematic: the CMOS (complementary metal-oxide-semiconductor) control chiplet, the diamond chip
  with a register of two cells, and the links to other tiles, wired by signal type (microwave and radio-frequency (RF)
  drive, electrical lines, green pump light, red signal light, spin coupling, tile links).
* Sheet 2, a cross-section through the register pair, from the CMOS die to the microwave line, with a plan view.

Every block that stands for a Device Library entry names it (adamas.qdl); its status badge, temperature and key number are
read from that entry, never typed here. Blocks that no entry covers are marked as ADAMAS design (proposed). The drawings are
schematics: placement and sizes are illustrative and NOT TO SCALE. The two dimensions on sheet 2 are computed by tested
code (adamas.coupling, adamas.qdl) and carry their method.
"""
from __future__ import annotations

import math
import re
from pathlib import Path

from . import __version__, qdl

W, H = 420.0, 297.0                     # sheet size in millimetres (A3 landscape), y grows downward
BADGE = {"demonstrated": "D", "reported": "R", "simulated": "S", "proposed": "P", "cryogenic": "C"}
WIRE_KINDS = {  # kind: (meaning, line style for both renderers)
    "mw": ("microwave and RF drive", "solid"),
    "dc": ("gate voltage or photocurrent (electrical)", "solid-thin"),
    "green": ("green pump light", "dashdot"),
    "red": ("red signal light", "dashed"),
    "spin": ("quantum coupling between spins", "dotted"),
    "link": ("link to another tile", "longdash"),
}
KEY_FOM = {  # device: figure-of-merit key shown in the parts list (the value and its source come from adamas.qdl)
    "QDL-01": "f1q", "QDL-02": "memory", "QDL-03": "cnot", "QDL-04": "gate", "QDL-05": "nuclear_ss", "QDL-06": "pol",
    "QDL-07": "nv_minus", "QDL-09": "gain", "QDL-11": "zpl",
}
LEGEND_NOTES = ["dashed box: proposed or cryogenic", "bottom row of the chip: one set per cell"]
DESIGN = {"drv", "amp"}                 # blocks no Device Library entry covers: ADAMAS design, labeled proposed

# ---- sheet 1: system schematic. (id, device, lines of text, x, y, w, h, kind); kind "frame" is a container --------
_S1_BLOCKS = [
    ("cmos", "QDL-27", ["CMOS CONTROL CHIPLET", "QDL-27 · 300 K"], 18, 32, 90, 128, "frame"),
    ("syn", "QDL-27", ["Microwave and RF", "synthesizer"], 26, 42, 74, 20, "block"),
    ("drv", None, ["Gate-voltage driver", "(ADAMAS design)"], 26, 70, 74, 20, "block"),
    ("pd", "QDL-27", ["Photodiode and filter"], 26, 98, 74, 20, "block"),
    ("amp", None, ["Photocurrent amplifier", "(ADAMAS design)"], 26, 126, 74, 20, "block"),
    ("light", None, ["Green LED or laser", "(as packaged in QDL-28)"], 26, 170, 74, 22, "block"),
    ("chip", None, ["DIAMOND CHIP", "¹²C cap on substrate · 300 K"], 128, 32, 172, 168, "frame"),
    ("mw", "QDL-08", ["Microwave and RF line (coplanar waveguide), terminated"], 138, 40, 152, 16, "block"),
    ("reg", None, ["REGISTER OF TWO CELLS"], 132, 62, 164, 86, "frame"),
    ("cellA", None, ["CELL A"], 136, 70, 60, 74, "frame"),
    ("cellB", None, ["CELL B"], 232, 70, 60, 74, "frame"),
    ("eA", "QDL-01", ["NV electron qubit"], 141, 80, 50, 18, "block"),
    ("nA", "QDL-02", ["Nuclear-spin memory", "(¹⁵N or ¹³C)"], 141, 120, 50, 18, "block"),
    ("eB", "QDL-01", ["NV electron qubit"], 237, 80, 50, 18, "block"),
    ("nB", "QDL-02", ["Nuclear-spin memory", "(¹⁵N or ¹³C)"], 237, 120, 50, 18, "block"),
    ("reset", "QDL-06", ["Optical reset"], 136, 152, 38, 16, "block"),
    ("elec", "QDL-07", ["Charge-control", "electrodes"], 178, 152, 36, 16, "block"),
    ("pcel", "QDL-05", ["Photocurrent", "electrodes"], 218, 152, 34, 16, "block"),
    ("coll", "QDL-09", ["Photon collector"], 256, 152, 36, 16, "block"),
    ("links", None, ["LINKS TO OTHER TILES"], 320, 32, 82, 168, "frame"),
    ("photonic", "QDL-11", ["Photonic link node", "CRYOGENIC ONLY (4 K)"], 328, 44, 66, 26, "block"),
    ("opto", "QDL-13", ["Optomechanical repeater"], 328, 78, 66, 22, "block"),
    ("phonon", "QDL-14", ["Phonon (strain) bus"], 328, 106, 66, 22, "block"),
    ("magnon", "QDL-15", ["Ferromagnet coupler"], 328, 134, 66, 22, "block"),
    ("nuclear", "QDL-16", ["Nuclear-spin coupler"], 328, 162, 66, 22, "block"),
]
# (from, side, to, side, kind, device or None, label lines, options); sides n/s/e/w. Options: "at" is the attach
# coordinate along the side (one value for both ends or a pair), "mid" the elbow coordinate, "via" an explicit list of
# points, "lab" the left end and middle height of a label placed by hand.
_S1_WIRES = [
    ("syn", "e", "mw", "w", "mw", None, [], {"mid": 119}),
    ("mw", "s", "cellA", "n", "mw", None, [], {"at": 166}),
    ("mw", "s", "cellB", "n", "mw", None, ["microwave and RF"], {"at": 262, "lab": (263.5, 66)}),
    ("eA", "s", "nA", "n", "spin", "QDL-03", ["controlled-NOT", "(CNOT)"], {}),
    ("eB", "s", "nB", "n", "spin", "QDL-03", ["controlled-NOT", "(CNOT)"], {}),
    ("eA", "e", "eB", "w", "spin", "QDL-04", ["dipolar coupler"], {}),
    ("nA", "e", "nB", "w", "spin", "QDL-10", ["dark-spin chain"], {}),
    ("drv", "e", "elec", "s", "dc", None, [], {"via": [(100, 80), (116, 80), (116, 174), (196, 174), (196, 168)]}),
    ("elec", "n", "reg", "s", "dc", None, [], {"at": 196}),
    ("light", "e", "reset", "w", "green", None, [], {"via": [(100, 181), (124, 181), (124, 160), (136, 160)]}),
    ("reset", "n", "reg", "s", "green", None, [], {"at": 155}),
    ("reg", "s", "pcel", "n", "dc", None, [], {"at": 235}),
    ("pcel", "s", "amp", "e", "dc", None, [], {"via": [(235, 168), (235, 184), (110, 184), (110, 136), (100, 136)]}),
    ("reg", "s", "coll", "n", "red", None, [], {"at": 274}),
    ("coll", "s", "pd", "e", "red", None, [], {"via": [(274, 168), (274, 190), (113, 190), (113, 108), (100, 108)]}),
    ("cellB", "e", "links", "w", "link", None, ["link port"], {"at": 107}),
]


def _dev(dev_id: str) -> dict:
    return next(d for d in qdl.DEVICES if d["id"] == dev_id)


def status(dev_id: str | None) -> str | None:
    return _dev(dev_id)["status"]["label"] if dev_id else None


def _side(b: dict, side: str, at: float | None) -> tuple[float, float]:
    x, y, w, h = b["x"], b["y"], b["w"], b["h"]
    if side in "ns":
        return (at if at is not None else x + w / 2, y if side == "n" else y + h)
    return (x if side == "w" else x + w, at if at is not None else y + h / 2)


def route(a: tuple, sa: str, b: tuple, sb: str, mid: float | None = None) -> list[tuple[float, float]]:
    """An orthogonal path from a to b: straight when aligned, else three segments with the elbow at `mid`."""
    if a[0] == b[0] or a[1] == b[1]:
        return [a, b]
    if sa in "ew":
        m = mid if mid is not None else (a[0] + b[0]) / 2
        return [a, (m, a[1]), (m, b[1]), b]
    m = mid if mid is not None else (a[1] + b[1]) / 2
    return [a, (a[0], m), (b[0], m), b]


def _blocks(rows) -> list[dict]:
    out = []
    for bid, dev, lines, x, y, w, h, kind in rows:
        st = status(dev) if dev else ("proposed" if bid in DESIGN else None)
        out.append({"id": bid, "device": dev, "lines": lines, "x": x, "y": y, "w": w, "h": h, "kind": kind, "status": st,
                    "badge": BADGE.get(st) if st and kind == "block" else None})
    return out


def sheet1() -> dict:
    blocks = _blocks(_S1_BLOCKS)
    by = {b["id"]: b for b in blocks}
    wires = []
    for fa, sa, fb, sb, kind, dev, label, opt in _S1_WIRES:
        at = opt.get("at")
        at_a, at_b = (at if isinstance(at, tuple) else (at, at)) if at is not None else (None, None)
        pts = opt.get("via") or route(_side(by[fa], sa, at_a), sa, _side(by[fb], sb, at_b), sb, opt.get("mid"))
        st = status(dev)
        wires.append({"from": fa, "to": fb, "kind": kind, "device": dev, "label": label, "status": st, "badge": BADGE.get(st) if st else None,
                      "points": [[round(px, 2), round(py, 2)] for px, py in pts], "proposed": st == "proposed", "lab": opt.get("lab")})
    return {"id": 1, "title": "ROOM-TEMPERATURE QUBIT TILE · SYSTEM SCHEMATIC", "blocks": blocks, "wires": wires,
            "parts": parts_list(blocks, wires)}


def _fom_text(dev_id: str) -> tuple[str, str, list[str]]:
    """(key number, its conditions, its sources) for the parts list."""
    key = KEY_FOM.get(dev_id)
    if not key:
        return "—", "", []
    f = _dev(dev_id)["fom"][key]; c = f["current"]
    v = c["value"]
    txt = f"{v:.2f}" if c["label"] == "simulated" else f"{v:g}"
    refs = list(c.get("refs") or [])
    if not refs:                               # a computed value names the module that computes it
        m = re.search(r"adamas\.\w+", c.get("conditions") or "")
        refs = [m.group(0) if m else "adamas.qdl"]
    return f"{f['name']}: {txt}{' ' + f['unit'] if f['unit'] else ''} ({c['label']})", c.get("conditions") or "", refs


def parts_list(blocks: list[dict], wires: list[dict]) -> list[dict]:
    """One row per Device Library entry drawn on sheet 1, in order of first appearance."""
    seen, rows = [], []
    for item in blocks + wires:
        d = item.get("device")
        if d and d not in seen:
            seen.append(d)
    for d in seen:
        dev = _dev(d); key, cond, refs = _fom_text(d)
        rows.append({"device": d, "name": dev["name"], "status": dev["status"]["label"], "badge": BADGE[dev["status"]["label"]],
                     "temperature_k": dev["status"]["temperature_k"], "key": key, "conditions": cond,
                     "refs": refs or list(dev["status"]["refs"]), "note": dev["status"].get("note", "")})
    return rows


def _implant_kev() -> tuple[float, float]:
    """The implant energies of traveler step S06, read from its parameter table."""
    from .traveler import STEPS
    s06 = next(s for s in STEPS if s["id"] == "S06")
    val = next(v for k, v, _ in s06["params"] if k == "Energy")
    lo, hi = re.search(r"([\d.]+) to ([\d.]+) keV", val).groups()
    return float(lo), float(hi)


# ---- layer thicknesses, read from the traveler steps that make each layer (v0.57.0) ---------------------------------
# Each entry names the step and parameter whose text holds the thickness, and a pattern for the numbers in that text.
# A layer no step gives a thickness for says why instead. Nothing here is typed in: the numbers come from adamas.traveler.
_THICK = {
    "cmos": None, "bond": None, "sub": None,
    "cap": ("S03", "Thickness", None),                         # traveler.CAP_PATTERN, shared with the S03 qubit check
    "ox": ("S13", None, None),                                   # two options, read separately below
    "gate": ("S14", "Metal", r"(\d+)/(\d+) nm"),
    "gnd1": ("S16", "Metal", r"(\d+)/(\d+) nm"), "sig": ("S16", "Metal", r"(\d+)/(\d+) nm"),
    "gnd2": ("S16", "Metal", r"(\d+)/(\d+) nm"), "pc": ("S16", "Metal", r"(\d+)/(\d+) nm"),
}
_NOT_GIVEN = {
    "cmos": "set by the CMOS foundry process, which the ADAMAS traveler does not cover",
    "bond": "not given: step S19 names the die attach but no thickness",
    "sub": "not given: step S01 gives the plate size but no thickness",
}


def _step(sid: str) -> dict:
    from .traveler import STEPS
    return next(s for s in STEPS if s["id"] == sid)


def _param(sid: str, key: str) -> tuple[str, list[str]]:
    _, val, src = next(p for p in _step(sid)["params"] if p[0] == key)
    return val, re.findall(r"\[([^\]]+)\]", src)


def _nm(lo: float, hi: float) -> str:
    return f"{lo:g} nm" if lo == hi else f"{lo:g} to {hi:g} nm"


def thicknesses() -> list[dict]:
    """The thickness of every layer and metal on sheet 2, read from the traveler: the step, its parameter text verbatim,
    the numbers in nm, the sources, whether the traveler gives it only as an example, and a short label for the drawing.
    A layer the traveler gives no thickness for has nm None and a reason."""
    out = []
    for lid, spec in _THICK.items():
        if spec is None:
            out.append({"id": lid, "step": None, "text": None, "nm": None, "refs": [], "example": False,
                        "reason": _NOT_GIVEN[lid], "label": "thickness not in the traveler", "nm_text": "—"})
            continue
        sid, key, pat = spec
        if lid == "ox":                       # S13 offers two ALD options; the qubit variant does not choose one
            opts = []
            for k, v, src in _step(sid)["params"]:
                if not k.startswith("Option"):
                    continue
                m = re.search(r"(\d+(?:\.\d+)?) to (\d+(?:\.\d+)?) nm", v) or re.search(r"about (\d+(?:\.\d+)?) nm", v)
                if m is None:
                    raise ValueError(f"{sid} {k}: no thickness in nm in {v!r}")
                nums = [float(g) for g in m.groups()]
                opts.append({"option": k, "text": v, "nm": [nums[0], nums[-1]], "refs": re.findall(r"\[([^\]]+)\]", src)})
            if len(opts) != 2:
                raise ValueError(f"{sid}: expected options A and B, found {len(opts)}")
            a, b = opts
            out.append({"id": lid, "step": sid, "text": "; ".join(f"{o['option']}: {o['text']}" for o in opts),
                        "nm": [min(a["nm"][0], b["nm"][0]), max(a["nm"][1], b["nm"][1])], "options": opts,
                        "refs": sorted({r for o in opts for r in o["refs"]}), "example": False, "reason": None,
                        "label": f"about {_nm(*a['nm'])} (option A, with NO₂) or {_nm(*b['nm'])} (option B) ({sid})",
                        "nm_text": f"about {_nm(*a['nm'])} (option A, made for use with NO₂) or {_nm(*b['nm'])} (option B)"})
            continue
        val, refs = _param(sid, key)
        if pat is None:
            from .traveler import CAP_PATTERN as pat
        m = re.search(pat, val)
        if m is None:
            raise ValueError(f"{sid} {key}: no thickness matching {pat!r} in {val!r}")
        nums = [float(g) for g in m.groups()]
        example = "for example" in val
        if "/" in pat:                        # a Ti/Au stack: the total is the sum of the two films
            total = sum(nums)
            nm, label = [total, total], f"Ti/Au {nums[0]:g}/{nums[1]:g} nm ({sid}{', example' if example else ''})"
            nm_text = f"{nums[0]:g} + {nums[1]:g} = {total:g} nm{' (example)' if example else ''}"
        else:
            nm, label, nm_text = nums, f"{_nm(*nums)} ({sid})", _nm(*nums)
        out.append({"id": lid, "step": sid, "text": val, "nm": nm, "refs": refs, "example": example, "reason": None, "label": label,
                    "nm_text": nm_text})
    return out


def nv_inside_cap() -> dict:
    """Whether nearly all NVs of the S06 implant lie inside the thinnest ¹²C-enriched cap of S03: the bound is the mean depth
    plus three straggles at the highest energy (adamas.coupling rule of thumb; about 0.1 % of a Gaussian profile lies
    deeper, and channeling tails are not modeled until a SRIM run replaces the rule). Computed."""
    from .coupling import implant_rule_of_thumb
    _, e1 = _implant_kev()
    mean, straggle = implant_rule_of_thumb(e1)
    cap = next(t for t in thicknesses() if t["id"] == "cap")["nm"][0]
    bound = mean + 3 * straggle
    return {"bound_nm": bound, "mean_nm": mean, "straggle_nm": straggle, "cap_min_nm": cap, "margin_nm": cap - bound,
            "inside": bound < cap, "energy_kev": e1, "text": {k: f"{v:g}" for k, v in
            (("bound_nm", bound), ("margin_nm", cap - bound), ("cap_min_nm", cap), ("energy_kev", e1))}}


def _sup(e: int) -> str:
    return str(e).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))


def drawn_larger(h_mm: float, nm: list[float]) -> str:
    """How many times larger a layer is drawn than it is: drawn height over real thickness, rounded to one figure."""
    def one(x: float) -> str:
        e = math.floor(math.log10(x)); m = round(x / 10 ** e)
        if m == 10:
            m, e = 1, e + 1
        return f"{m} × 10{_sup(e)}"
    lo, hi = h_mm * 1e6 / nm[1], h_mm * 1e6 / nm[0]
    return one(lo) if one(lo) == one(hi) else f"{one(lo)} to {one(hi)}"


# ---- sheet 2: cross-section of the register pair. Layer heights are drawn, not measured (NOT TO SCALE). -----------
_S2_LAYERS = [  # (id, device, text, drawn height in mm)
    ("cmos", "QDL-27", "CMOS die: synthesizer, photodiode, filter", 26),
    ("bond", "QDL-27", "Bond (flip-chip or wire bond)", 8),
    ("sub", None, "Diamond substrate", 36),
    ("cap", "QDL-01", "¹²C-enriched diamond cap with NV centers", 30),
    ("ox", "QDL-01", "Al₂O₃ gate insulator and passivation", 8),
]
_X0, _X1, _YB = 30.0, 270.0, 232.0          # cross-section extent and bottom edge


def sheet2() -> dict:
    layers, y = [], _YB
    for lid, dev, text, h in _S2_LAYERS:
        y -= h
        st = status(dev)
        layers.append({"id": lid, "device": dev, "lines": [text], "x": _X0, "y": y, "w": _X1 - _X0, "h": h, "kind": "layer",
                       "status": st, "badge": BADGE.get(st) if st else None})
    top = y                                   # top of the passivation
    thick = {t["id"]: t for t in thicknesses()}
    for l in layers:                          # the thickness is printed at the right end of each layer
        l["thick"] = thick[l["id"]]["label"]
    cap = next(l for l in layers if l["id"] == "cap")
    e0, e1 = _implant_kev()
    lo, hi = qdl.nv_depth_nm(e0), qdl.nv_depth_nm(e1)
    nv_y = cap["y"] + 9                       # drawn NV row (depth exaggerated for legibility)
    parts = [  # metal on top of the stack: (id, device, text, x, w, h)
        ("gnd1", "QDL-08", "ground", 46, 34, 7), ("sig", "QDL-08", "signal", 110, 22, 7), ("gnd2", "QDL-08", "ground", 162, 34, 7),
        ("gate", "QDL-07", "gate", 210, 18, 6), ("pc", "QDL-05", "photocurrent", 234, 30, 6),
    ]
    for pid, dev, text, x, w, h in parts:
        layers.append({"id": pid, "device": dev, "lines": [text], "x": x, "y": top - h, "w": w, "h": h, "kind": "metal",
                       "status": status(dev), "badge": None, "thick": thick[pid]["label"]})
    nvs = [{"id": "nv1", "x": 138.0, "y": nv_y}, {"id": "nv2", "x": 152.0, "y": nv_y}]
    rmax, cap_chk = qdl.r_max_nm(), nv_inside_cap()
    dims = [
        {"id": "depth", "x": 100.0, "y0": cap["y"], "y1": nv_y, "text": f"NV depth {lo:.1f} to {hi:.0f} nm",
         "note": f"¹⁵N⁺ implanted at {e0:g} to {e1:g} keV (traveler step S06) at about 1.5 nm per keV with about 40 % straggle, "
                 "a rule of thumb from shallow-implant data [pezzagna2010] (adamas.coupling); a run of SRIM, the Stopping and "
                 "Range of Ions in Matter program [ziegler2010], replaces it. Nearly all NVs lie inside the cap: mean depth plus three straggles at "
                 f"{e1:g} keV = {cap_chk['bound_nm']:g} nm, {cap_chk['margin_nm']:g} nm above the bottom of the thinnest ¹²C-enriched cap "
                 f"({cap_chk['cap_min_nm']:g} nm, traveler step S03 [teraji2015] [balasubramanian2009])"},
        {"id": "pair", "x0": 138.0, "x1": 152.0, "y": nv_y + 7, "text": f"pair spacing ≤ {rmax:.1f} nm",
         "note": "largest spacing at which the coherence-limited gate bound still reaches 0.99, with the dipolar coupling computed "
                 "from physical constants (adamas.coupling) and T₂ = 1.8 ms [balasubramanian2009] (adamas.qdl.r_max_nm)"},
    ]
    y = 255
    for d in dims:                            # the notes under the sheet, wrapped to stay left of the title block
        d["note_lines"] = _wrap(f"{d['text']}: {d['note']}", 130); d["note_y"] = y; y += 3.2 * len(d["note_lines"]) + 2.5
    callouts = [  # notes to the right of the section, each at the height of what it describes
        {"x": _X1 + 4, "y": top - 4, "text": ["gold coplanar waveguide (QDL-08),", "gate (QDL-07), photocurrent (QDL-05);",
                                               f"waveguide and photocurrent: {thick['sig']['label']}", f"gate: {thick['gate']['label']}"]},
        {"x": _X1 + 4, "y": nv_y, "text": ["two NV qubits, one per cell, in the gap", "beside the signal line (QDL-01, QDL-04)"]},
    ]
    plan = {"x": _X0, "y": 36.0, "w": _X1 - _X0, "h": 62.0, "cut_y": 67.0, "title": "PLAN VIEW (cut A–A marked)",
            "strips": [{"id": p["id"], "x": p["x"], "w": p["w"], "text": p["lines"][0], "full": p["device"] == "QDL-08"}
                       for p in layers if p["kind"] == "metal"],
            "nvs": [{"id": n["id"], "x": n["x"], "y": 67.0} for n in nvs]}
    return {"id": 2, "title": "REGISTER PAIR (CELLS A AND B) · CROSS-SECTION A–A", "blocks": layers, "nvs": nvs, "dims": dims,
            "callouts": callouts, "plan": plan, "depth_nm": [lo, hi], "implant_kev": [e0, e1], "r_max_nm": rmax,
            "thicknesses": [dict(t, layer=next(b["lines"][0] + {"gnd1": ", left", "gnd2": ", right"}.get(b["id"], "")
                                               + (f" ({b['device']})" if b["kind"] == "metal" else "")
                                               for b in layers if b["id"] == t["id"]),
                                 drawn_larger=drawn_larger(next(b["h"] for b in layers if b["id"] == t["id"]), t["nm"]) if t["nm"] else None)
                            for t in thick.values()],
            "nv_cap": cap_chk}


def title_block(sheet: dict, n: int = 2) -> dict:
    return {"x": 306, "y": 206, "w": 96, "h": 76, "rows": [
        ("PROJECT", "ADAMAS room-temperature diamond quantum program"),
        ("DRAWING", sheet["title"]),
        ("SHEET", f"{sheet['id']} of {n}"), ("REVISION", f"v{__version__}"),
        ("SCALE", "NOT TO SCALE"),
        ("STATUS", "schematic; device data cited, layout illustrative"),
        ("DRAWN BY", "adamas.blueprint (generated, tested)"),
    ]}


def to_json() -> dict:
    s1, s2 = sheet1(), sheet2()
    return {"w": W, "h": H, "badges": BADGE, "wire_kinds": {k: v[0] for k, v in WIRE_KINDS.items()}, "legend_notes": LEGEND_NOTES,
            "sheets": [dict(s1, title_block=title_block(s1)), dict(s2, title_block=title_block(s2))]}


# ---- checks used by the tests -----------------------------------------------------------------------------------
def _inside(px: float, py: float, b: dict, pad: float = 0.01) -> bool:
    return b["x"] + pad < px < b["x"] + b["w"] - pad and b["y"] + pad < py < b["y"] + b["h"] - pad


def wire_hits(sheet: dict) -> list[tuple[str, str]]:
    """Wires that cross the inside of a block (not a frame) other than their own two ends, sampled every 0.25 mm."""
    hits, blocks = [], [b for b in sheet["blocks"] if b["kind"] == "block"]
    for w in sheet["wires"]:
        for (x0, y0), (x1, y1) in zip(w["points"], w["points"][1:]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 0.25))
            for k in range(n + 1):
                px, py = x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n
                for b in blocks:
                    if b["id"] not in (w["from"], w["to"]) and _inside(px, py, b):
                        hits.append((f"{w['from']}->{w['to']}", b["id"]))
    return sorted(set(hits))


def overlaps(sheet: dict) -> list[tuple[str, str]]:
    bs = [b for b in sheet["blocks"] if b["kind"] == "block"]
    out = []
    for i, a in enumerate(bs):
        for b in bs[i + 1:]:
            if a["x"] < b["x"] + b["w"] and b["x"] < a["x"] + a["w"] and a["y"] < b["y"] + b["h"] and b["y"] < a["y"] + a["h"]:
                out.append((a["id"], b["id"]))
    return out


def shared_segments(sheet: dict) -> list[tuple[str, str]]:
    """Pairs of wires that run along the same line over a stretch, so they would read as one wire (wires of one kind
    that leave or reach the same block may share a stub)."""
    segs = []
    for w in sheet["wires"]:
        for p, q in zip(w["points"], w["points"][1:]):
            segs.append((w, p, q))
    out = []
    for i, (wa, a0, a1) in enumerate(segs):
        for wb, b0, b1 in segs[i + 1:]:
            if wa["kind"] == wb["kind"] and (wa["from"] == wb["from"] or wa["to"] == wb["to"]):
                continue
            for ax in (0, 1):
                if a0[ax] == a1[ax] == b0[ax] == b1[ax]:
                    o = 1 - ax
                    lo, hi = max(min(a0[o], a1[o]), min(b0[o], b1[o])), min(max(a0[o], a1[o]), max(b0[o], b1[o]))
                    if hi - lo > 0.5:
                        out.append((f"{wa['from']}->{wa['to']}", f"{wb['from']}->{wb['to']}"))
    return out


def _segments(sheet: dict):
    for w in sheet.get("wires", []):
        for p, q in zip(w["points"], w["points"][1:]):
            yield w, p, q


def false_junctions(sheet: dict) -> list[tuple[str, str]]:
    """Wire ends that touch another wire's segment away from a block edge, so they would read as a junction."""
    out = []
    for w in sheet.get("wires", []):
        for end in (w["points"][0], w["points"][-1]):
            for o, p, q in _segments(sheet):
                if o is w:
                    continue
                if (p[0] == q[0] == end[0] and min(p[1], q[1]) <= end[1] <= max(p[1], q[1])) or \
                   (p[1] == q[1] == end[1] and min(p[0], q[0]) <= end[0] <= max(p[0], q[0])):
                    out.append((f"{w['from']}->{w['to']}", f"{o['from']}->{o['to']}"))
    return out


def crossings(sheet: dict) -> list[tuple[str, str, tuple[float, float]]]:
    """Points where a horizontal segment of one wire crosses a vertical segment of another (drawn without a dot)."""
    out = []
    for a, p, q in _segments(sheet):
        if p[1] != q[1]:
            continue
        for b, r, t in _segments(sheet):
            if b is a or r[0] != t[0]:
                continue
            if min(p[0], q[0]) < r[0] < max(p[0], q[0]) and min(r[1], t[1]) < p[1] < max(r[1], t[1]):
                out.append((f"{a['from']}->{a['to']}", f"{b['from']}->{b['to']}", (r[0], p[1])))
    return out


CHAR_W, LABEL_PT = 0.6, 1.8                  # monospace advance per character (in font sizes) and wire-label size (mm)


def label_boxes(sheet: dict) -> list[tuple[dict, tuple[float, float, float, float]]]:
    """The box (x0, y0, x1, y1) of each wire label line, as both renderers place it."""
    out = []
    for w in sheet.get("wires", []):
        tag = wire_tag(w)
        if not tag:
            continue
        lx, ly, vertical = label_anchor(w)
        for k, t in enumerate(tag):
            wd, h = len(t) * CHAR_W * LABEL_PT, LABEL_PT
            if vertical:
                cy = ly + (k - (len(tag) - 1) / 2) * 2.8
                out.append((w, (lx + 1.5, cy - h / 2, lx + 1.5 + wd, cy + h / 2)))
            else:
                cy = ly + 2.6 + 2.6 * k
                out.append((w, (lx - wd / 2, cy - h / 2, lx + wd / 2, cy + h / 2)))
    return out


def frame_title_boxes(sheet: dict) -> list[tuple[dict, tuple[float, float, float, float]]]:
    """The box of each frame's title, as the renderers draw it (2.1 mm text 3 mm in, 4.5 mm down)."""
    out = []
    for b in sheet["blocks"]:
        if b["kind"] == "frame":
            t = "  ·  ".join(b["lines"]); wd = len(t) * CHAR_W * 2.1
            out.append(({"label": [t], "id": b["id"]}, (b["x"] + 3, b["y"] + 3.4, b["x"] + 3 + wd, b["y"] + 5.6)))
    return out


def label_clashes(sheet: dict) -> list[tuple[str, str]]:
    """Wire labels and frame titles that a wire runs through or that overlap a block or a frame edge."""
    out = []
    for w, (x0, y0, x1, y1) in label_boxes(sheet) + frame_title_boxes(sheet):
        name = "/".join(w["label"])
        for o, p, q in _segments(sheet):
            if o is w:
                continue
            if p[0] == q[0] and x0 < p[0] < x1 and min(p[1], q[1]) < y1 and max(p[1], q[1]) > y0:
                out.append((name, f"{o['from']}->{o['to']}"))
            if p[1] == q[1] and y0 < p[1] < y1 and min(p[0], q[0]) < x1 and max(p[0], q[0]) > x0:
                out.append((name, f"{o['from']}->{o['to']}"))
        for b in sheet["blocks"]:
            if b["id"] == w.get("id"):
                continue
            bx0, by0, bx1, by1 = b["x"], b["y"], b["x"] + b["w"], b["y"] + b["h"]
            if b["kind"] == "frame":
                edges_x, edges_y = (bx0, bx1), (by0, by1)
                if any(x0 < e < x1 and y1 > by0 and y0 < by1 for e in edges_x) or any(y0 < e < y1 and x1 > bx0 and x0 < bx1 for e in edges_y):
                    out.append((name, b["id"]))
            elif x0 < bx1 and bx0 < x1 and y0 < by1 and by0 < y1:
                out.append((name, b["id"]))
    return out


def text_overflow(sheet: dict, size: float = 2.3) -> list[str]:
    """Blocks whose text lines are wider than the block at the drawn font size."""
    return [b["id"] for b in sheet["blocks"] if b["kind"] == "block"
            and max(len(t) for t in b["lines"]) * CHAR_W * size > b["w"] - 2]


def layer_text_clashes(sheet: dict) -> list[str]:
    """Layers whose name (2.3 mm, from the left) and thickness (1.9 mm, right-aligned) would run into each other."""
    out = []
    for b in sheet["blocks"]:
        if b["kind"] == "layer" and b.get("thick"):
            tag = b["lines"][0] + (f"   {b['device']} [{b['badge']}]" if b.get("device") else "")
            if b["x"] + 3 + len(tag) * CHAR_W * 2.3 + 2 > b["x"] + b["w"] - 3 - len(b["thick"]) * CHAR_W * 1.9:
                out.append(b["id"])
    return out


# ---- matplotlib renderer for the figures ------------------------------------------------------------------------
BG, INK, GRID, ACC = "#123d73", "#eaf2ff", "#2b5d96", "#8fe3ff"
_LS = {"solid": dict(lw=1.6, ls="-"), "solid-thin": dict(lw=0.9, ls="-"), "dashdot": dict(lw=1.2, ls="-."),
       "dashed": dict(lw=1.2, ls="--"), "dotted": dict(lw=1.6, ls=":"), "longdash": dict(lw=1.2, ls=(0, (8, 2.5)))}


def label_anchor(w: dict) -> tuple[float, float, bool]:
    """Where a wire's label goes: the middle of its longest segment, and whether that segment is vertical (then the text
    starts 1.5 mm right of it; otherwise it is centered below). A hand-placed "lab" (left end, middle height) is returned
    as if it sat right of a vertical segment."""
    if w.get("lab"):
        return w["lab"][0] - 1.5, w["lab"][1], True
    segs = list(zip(w["points"], w["points"][1:]))
    (x0, y0), (x1, y1) = max(segs, key=lambda p: math.hypot(p[1][0] - p[0][0], p[1][1] - p[0][1]))
    return (x0 + x1) / 2, (y0 + y1) / 2, x0 == x1


def wire_tag(w: dict) -> list[str]:
    if not w["label"]:
        return []
    return list(w["label"]) + ([f"{w['device']} [{w['badge']}]"] if w["device"] else [])


def _draw(sheet: dict, path: Path) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    mm, pt = 1 / 25.4, 72 / 25.4
    mono = dict(family="DejaVu Sans Mono")
    fig = plt.figure(figsize=(W * mm, H * mm), facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")
    for g in range(10, int(W) - 9, 10):
        ax.plot([g, g], [10, H - 10], color=GRID, lw=0.3, zorder=0)
    for g in range(10, int(H) - 9, 10):
        ax.plot([10, W - 10], [g, g], color=GRID, lw=0.3, zorder=0)
    ax.add_patch(Rectangle((6, 6), W - 12, H - 12, fill=False, ec=INK, lw=1.4))
    ax.add_patch(Rectangle((10, 10), W - 20, H - 20, fill=False, ec=INK, lw=0.6))
    ax.text(18, 21, sheet["title"], color=INK, fontsize=4.4 * pt, weight="bold", va="center", **mono)
    ax.text(W - 18, 21, "NOT TO SCALE", color=ACC, fontsize=3.0 * pt, weight="bold", va="center", ha="right", **mono)
    for blk in sheet["blocks"]:
        x, y, w, h = blk["x"], blk["y"], blk["w"], blk["h"]
        if blk["kind"] == "frame":
            ax.add_patch(Rectangle((x, y), w, h, fill=False, ec=ACC, lw=0.9, ls=(0, (6, 3)), zorder=1))
            ax.text(x + 3, y + 4.5, "  ·  ".join(blk["lines"]), color=ACC, fontsize=2.1 * pt, va="center", **mono)
            continue
        dashed = blk.get("status") in ("proposed", "cryogenic")
        ax.add_patch(Rectangle((x, y), w, h, fc=BG, ec=INK, lw=1.0 if blk["kind"] != "layer" else 0.7, ls="--" if dashed else "-", zorder=2))
        if blk["kind"] == "layer":
            tag = blk["lines"][0] + (f"   {blk['device']} [{blk['badge']}]" if blk.get("device") else "")
            ax.text(x + 3, y + h / 2, tag, color=INK, fontsize=2.3 * pt, va="center", zorder=3, **mono)
            if blk.get("thick"):
                ax.text(x + w - 3, y + h / 2, blk["thick"], color=ACC, fontsize=1.9 * pt, ha="right", va="center", zorder=3, **mono)
            continue
        if blk["kind"] == "metal":
            ax.text(x + w / 2, y + h / 2, blk["lines"][0], color=INK, fontsize=1.9 * pt, ha="center", va="center", zorder=3, **mono)
            continue
        lines = blk["lines"] + ([blk["device"]] if blk.get("device") else [])
        for k, t in enumerate(lines):
            small = k >= len(blk["lines"])
            ax.text(x + w / 2, y + h / 2 + (k - (len(lines) - 1) / 2) * 3.3, t, color=ACC if small else INK,
                    fontsize=(1.9 if small else 2.3) * pt, ha="center", va="center", zorder=3, **mono)
        if blk.get("badge"):
            ax.add_patch(Rectangle((x + w - 5, y), 5, 4.6, fc=INK, ec=INK, zorder=3))
            ax.text(x + w - 2.5, y + 2.4, blk["badge"], color=BG, fontsize=2.3 * pt, weight="bold", ha="center", va="center", zorder=4, **mono)
    for wr in sheet.get("wires", []):
        xs, ys = zip(*wr["points"])
        ax.plot(xs, ys, color=ACC if wr["kind"] == "spin" else INK, zorder=1.5, alpha=0.65 if wr["proposed"] else 1,
                **_LS[WIRE_KINDS[wr["kind"]][1]])
        tag = wire_tag(wr)
        if tag:
            lx, ly, vertical = label_anchor(wr)
            for k, t in enumerate(tag):
                if vertical:
                    ax.text(lx + 1.5, ly + (k - (len(tag) - 1) / 2) * 2.8, t, color=INK, fontsize=1.8 * pt, va="center", zorder=3, **mono)
                else:
                    ax.text(lx, ly + 2.6 + 2.6 * k, t, color=INK, fontsize=1.8 * pt, ha="center", va="center", zorder=3, **mono)
    if sheet.get("plan"):
        p = sheet["plan"]
        ax.add_patch(Rectangle((p["x"], p["y"]), p["w"], p["h"], fill=False, ec=ACC, lw=0.8, ls=(0, (6, 3))))
        ax.text(p["x"] + 3, p["y"] + 4, p["title"], color=ACC, fontsize=2.0 * pt, va="center", **mono)
        for st in p["strips"]:
            y0, y1 = (p["y"] + 8, p["y"] + p["h"] - 2) if st["full"] else (p["cut_y"] - 8, p["cut_y"] + 8)
            ax.add_patch(Rectangle((st["x"], y0), st["w"], y1 - y0, fc=BG, ec=INK, lw=0.8, zorder=2))
            ax.text(st["x"] + st["w"] / 2, y0 + 3, st["text"], color=INK, fontsize=1.8 * pt, ha="center", va="center", zorder=3, **mono)
        for nv in p["nvs"]:
            ax.plot(nv["x"], nv["y"], "o", ms=1.4 * pt, mfc=ACC, mec=INK, zorder=4)
        ax.plot([p["x"] - 4, p["x"] + p["w"] + 4], [p["cut_y"], p["cut_y"]], color=ACC, lw=0.9, ls=(0, (10, 2, 2, 2)), zorder=3)
        for xx in (p["x"] - 7, p["x"] + p["w"] + 7):
            ax.text(xx, p["cut_y"], "A", color=ACC, fontsize=3.0 * pt, weight="bold", ha="center", va="center", **mono)
    for nv in sheet.get("nvs", []):
        ax.plot(nv["x"], nv["y"], "o", ms=1.8 * pt, mfc=ACC, mec=INK, zorder=4)
    for d in sheet.get("dims", []):
        arrow = dict(arrowstyle="<->", color=ACC, lw=0.8, shrinkA=0, shrinkB=0)
        if "y0" in d:
            ax.annotate("", (d["x"], d["y0"]), (d["x"], d["y1"]), arrowprops=arrow, zorder=4)
            ax.text(d["x"] - 2, d["y1"], d["text"], color=ACC, fontsize=2.0 * pt, ha="right", va="center", zorder=4, **mono)
        else:
            ax.annotate("", (d["x0"], d["y"]), (d["x1"], d["y"]), arrowprops=arrow, zorder=4)
            ax.text((d["x0"] + d["x1"]) / 2, d["y"] + 3.2, d["text"], color=ACC, fontsize=2.0 * pt, ha="center", va="center", zorder=4, **mono)
    for c in sheet.get("callouts", []):
        for k, t in enumerate(c["text"]):
            ax.text(c["x"], c["y"] + 3 * k, ("◀ " if k == 0 else "  ") + t, color=INK, fontsize=1.9 * pt, va="center", **mono)
    if sheet.get("dims"):
        ax.text(18, 248, "DIMENSIONS (computed; the drawing is NOT TO SCALE, layers and depths are drawn large to be read)", color=ACC,
                fontsize=2.0 * pt, weight="bold", **mono)
        for d in sheet["dims"]:
            for j, t in enumerate(d["note_lines"]):
                ax.text(18, d["note_y"] + 3.2 * j, t, color=INK, fontsize=1.75 * pt, **mono)
    if sheet.get("parts"):
        ax.text(18, 209, "PARTS LIST (from the Device Library; D demonstrated, R reported, S simulated, P proposed, C cryogenic)",
                color=ACC, fontsize=1.9 * pt, weight="bold", **mono)
        for k, r in enumerate(sheet["parts"]):
            t = "—" if r["temperature_k"] is None else f"{r['temperature_k']} K"
            ax.text(18, 214 + 3.9 * k, f"[{r['badge']}] {r['device']} {_cut(r['name'], 40):<40} {t:>5}  {_cut(r['key'], 64):<64} [{', '.join(r['refs'])}]",
                    color=INK, fontsize=1.55 * pt, va="center", **mono)
        lx = 246
        ax.text(lx, 209, "LINES", color=ACC, fontsize=1.9 * pt, weight="bold", **mono)
        for k, (kind, (meaning, style)) in enumerate(WIRE_KINDS.items()):
            yy = 215 + 6 * k
            ax.plot([lx, lx + 10], [yy, yy], color=ACC if kind == "spin" else INK, **_LS[style])
            for j, part in enumerate(_wrap(meaning, 40)):
                ax.text(lx + 12, yy + 2.4 * j, part, color=INK, fontsize=1.6 * pt, va="center", **mono)
        for j, t in enumerate(LEGEND_NOTES):
            ax.text(lx, 215 + 6 * len(WIRE_KINDS) + 1 + 3 * j, t, color=INK, fontsize=1.6 * pt, va="center", **mono)
    tb = sheet["title_block"]
    ax.add_patch(Rectangle((tb["x"], tb["y"]), tb["w"], tb["h"], fc=BG, ec=INK, lw=1.0, zorder=2))
    rh = tb["h"] / len(tb["rows"])
    for k, (lab, val) in enumerate(tb["rows"]):
        yy = tb["y"] + k * rh
        if k:
            ax.plot([tb["x"], tb["x"] + tb["w"]], [yy, yy], color=INK, lw=0.4, zorder=3)
        ax.text(tb["x"] + 2, yy + rh / 2, lab, color=ACC, fontsize=1.6 * pt, va="center", zorder=3, **mono)
        for j, part in enumerate(_wrap(val, 40)):
            ax.text(tb["x"] + 19, yy + rh / 2 + (j - (len(_wrap(val, 40)) - 1) / 2) * 2.5, part, color=INK, fontsize=1.6 * pt, va="center",
                    weight="bold" if lab == "SCALE" else "normal", zorder=3, **mono)
    fig.savefig(path, dpi=150, facecolor=BG); plt.close(fig)
    return path


def _cut(text: str, n: int) -> str:
    return text if len(text) <= n else text[:n - 1] + "…"


def _wrap(text: str, n: int) -> list[str]:
    out, cur = [], ""
    for word in text.split():
        if cur and len(cur) + 1 + len(word) > n:
            out.append(cur); cur = word
        else:
            cur = f"{cur} {word}".strip()
    return out + [cur] if cur else out


def figure(out: Path | str = "docs/img") -> Path:
    """Figure 67: the system schematic of the qubit tile (sheet 1)."""
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    s = sheet1(); s["title_block"] = title_block(s)
    return _draw(s, out / "fig67_blueprint_system.png")


def section_figure(out: Path | str = "docs/img") -> Path:
    """Figure 68: the cross-section of one register cell (sheet 2)."""
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    s = sheet2(); s["title_block"] = title_block(s)
    return _draw(s, out / "fig68_blueprint_section.png")


# ---- generated document ---------------------------------------------------------------------------------------
def _name(sheet: dict, bid: str) -> str:
    b = next(x for x in sheet["blocks"] if x["id"] == bid)
    return " ".join(b["lines"]) if b["kind"] != "frame" else b["lines"][0].split(" (")[0].title()


def document() -> str:
    s1, s2 = sheet1(), sheet2()
    rows = "\n".join(f"| {r['device']} | {r['name']} | {r['status']} | {'—' if r['temperature_k'] is None else str(r['temperature_k']) + ' K'} | "
                     f"{r['key']}{' (' + r['conditions'] + ')' if r['conditions'] else ''} | {' '.join(f'[{x}]' for x in r['refs'])} |"
                     for r in s1["parts"])
    wires = "\n".join(f"| {_name(s1, w['from'])} | {_name(s1, w['to'])} | {WIRE_KINDS[w['kind']][0]} | {w['device'] or '—'} | {w['status'] or '—'} |"
                      for w in s1["wires"])
    design = ", ".join(" ".join(b["lines"][:1]).lower() for b in s1["blocks"] if b["id"] in DESIGN)
    dims = "\n".join(f"- **{d['text']}**: {d['note']}." for d in s2["dims"])
    thick = "\n".join(f"| {t['layer']} | {t['nm_text']} | "
                      f"{(t['step'] + ': ' + t['text']) if t['step'] else t['reason']} | "
                      f"{' '.join(f'[{r}]' for r in t['refs']) or ('no source in the traveler' if t['step'] else '—')} | "
                      f"{t['drawn_larger'] or '—'} |" for t in s2["thicknesses"])
    cap = s2["nv_cap"]
    return f"""# Blueprint of the qubit tile

*Generated by `adamas.blueprint` (`python -m adamas.cli build docs`); do not edit by hand. Figures 67 and 68:
[docs/img/fig67_blueprint_system.png](img/fig67_blueprint_system.png), [docs/img/fig68_blueprint_section.png](img/fig68_blueprint_section.png).
Interactive version: [Blueprint](https://normansrule.github.io/adamas-diamond-framework/blueprint.html).*

Two drawing sheets show how the Device Library's parts fit into one room-temperature qubit tile. They are **schematics**:
placement and sizes are illustrative and **not to scale**. Every block that stands for a Device Library entry names it,
and its status badge, temperature and key number are read from `adamas.qdl`, so the drawing cannot drift from the
evidence. Blocks no entry covers ({design}) are marked as ADAMAS design and badged proposed. A demonstrated badge means
that part was shown on its own; the whole tile is the ADAMAS design and has not been built. Tests check that every block
and wire is drawn from a real entry, that no wire runs through a block or a label, that wires start and end on their
blocks, that no wire end reads as a false junction, and that the text fits its box.

## Sheet 1: system schematic

The tile has three parts. A CMOS (complementary metal-oxide-semiconductor) control chiplet (QDL-27) synthesizes the
microwave and radio-frequency (RF) drive and holds the photodiode; continuous-wave drive and optical detection from such a
chiplet are demonstrated [kim2019cmos], and pulsed gates from it are proposed [ibrahim2021]. The diamond chip carries a
register of two cells. Each cell is a nitrogen-vacancy (NV) electron qubit (QDL-01) with a nuclear-spin memory (QDL-02,
the NV's own ¹⁵N nucleus or a nearby ¹³C), joined by the controlled-NOT (CNOT) gate through the hyperfine interaction
(QDL-03). The microwave line drives the electrons and its RF drives the nuclei. Every cell has its own optical reset
(QDL-06), charge-control electrodes (QDL-07), photocurrent electrodes (QDL-05) and photon collector (QDL-09); the sheet
draws them once for the register. Red light from the collector goes to the photodiode and photocurrent goes to an
amplifier. The cells talk through the dipolar coupler (QDL-04) or, in the proposed version, a dark-spin chain (QDL-10).
The links to other tiles are options: the photonic link works only at cryogenic temperature (QDL-11), and the
room-temperature links (QDL-13 to QDL-16) are proposals. The green light source is drawn as packaged in the sensor
module (QDL-28); that entry is a sensor product, so it is not in the parts list.

Parts list (badges: D demonstrated, R reported, S simulated, P proposed, C cryogenic):

| Device | Name | Status | Temperature | Key number | Source |
|---|---|---|---|---|---|
{rows}

Wires:

| From | To | Carries | Device | Status |
|---|---|---|---|---|
{wires}

## Sheet 2: cross-section of the register pair

The cut A–A runs through both cells, whose two NV electrons sit in the gap beside the signal line of the coplanar
waveguide. From the bottom: the CMOS die (QDL-27), the bond, the diamond substrate, the ¹²C-enriched cap with the NV
centers (QDL-01), the Al₂O₃ gate insulator and passivation, and on top the gold coplanar waveguide (QDL-08), a gate electrode (QDL-07) and
photocurrent electrodes (QDL-05). Layer heights and the NV depth are drawn large so they can be read; the two dimensions
printed on the sheet are computed:

{dims}

Layer thicknesses are read from the traveler step that makes each layer (`adamas.traveler`) and printed on the sheet;
the drawing stays not to scale, and the last column says how many times larger each layer is drawn than it is. Where
the traveler gives a thickness only "for example", the sheet says so. Nearly all NVs sit in the ¹²C-enriched
(nuclear-spin-depleted) cap: the mean implant depth plus three straggles at {cap['text']['energy_kev']} keV is
{cap['text']['bound_nm']} nm, {cap['text']['margin_nm']} nm less than the thinnest cap ({cap['text']['cap_min_nm']} nm; computed,
channeling tails not modeled). The qubit variant of the traveler skips the NO₂ step (S12), which option A of S13 is
made for, but does not choose between the two Al₂O₃ options, so both are listed.

| Layer | Thickness | Traveler step | Source | Drawn larger by |
|---|---|---|---|---|
{thick}

Nothing on these sheets is a measured layout. The design that would replace them is a mask set built with ADAMAS-PDK-0
(`adamas.pdk0`) once the cell is proven in build-program phase P5.
"""


GOLDEN = Path(__file__).resolve().parent.parent / "web" / "tests" / "blueprint_golden.json"


def golden() -> dict:
    """The site data plus each wire's label anchor, for web/tests/blueprint.test.mjs."""
    d = to_json()
    d["anchors"] = [[list(label_anchor(w)) for w in sh.get("wires", [])] for sh in d["sheets"]]
    return d


def write_golden() -> Path:
    import json
    GOLDEN.write_text(json.dumps(golden(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return GOLDEN


def write(path: str = "docs/BLUEPRINT.md") -> str:
    Path(path).write_text(document(), encoding="utf-8")
    write_golden()
    return path
