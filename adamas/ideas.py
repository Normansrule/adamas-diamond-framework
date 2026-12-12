"""Build ideas (v0.60.0): applications, structures and builds made by combining Device Library parts.

Each idea is an ADAMAS combination of entries in `adamas.qdl`, so the idea itself is labeled proposed: nobody has
built that combination as written. What is not proposed is read, never typed: the use the idea rests on (a use case
of one of its parts, with that use case's own label and sources), each part's status and temperature, the process
route (the union of the parts' traveler steps), the machines (`qdl.route_atlas`), and the traveler steps a chosen
flow would have to add. The text holds no numbers of its own.
"""
from __future__ import annotations

from pathlib import Path

from . import qdl, traveler

ORDER = ["demonstrated", "reported", "simulated", "proposed", "cryogenic"]      # strongest evidence first

# Physical structures the parts are made in (what you hold in your hand).
STRUCTURES = {
    "plate": "Bulk plate: a polished diamond plate with a layer of NV (nitrogen-vacancy) centers near one face, read by a camera, a photodiode or a microwave cavity",
    "chip": "Patterned chip: shallow NVs under electrodes and a microwave line, made on the full traveler",
    "stack": "Chip stack: a diamond chip bonded to a CMOS (complementary metal-oxide-semiconductor) control chiplet",
    "tip": "Scanning tip: a diamond pillar with one NV at its end, scanned over a sample",
    "nano": "Nanodiamond or diamond powder: particles that carry NV centers or polarized nuclei into a liquid or a living cell",
    "culet": "Anvil culet: the flat tip of a diamond anvil with an NV layer, inside a pressure cell",
    "module": "Packaged module: diamond, light source, filter, photodiode and antenna in one box",
    "photonic": "Photonic chip: NVs coupled to waveguides or resonators that carry light between nodes",
    "die": "Transistor die with NV windows: diamond electronics and NV sensors on one die",
    "diode": "Diode chip: NV centers in the intrinsic layer of a grown diamond p-i-n diode",
}

DOMAINS = ["medicine and life", "electronics industry", "energy", "earth and navigation", "chemistry and materials",
           "physics research", "computing", "communication", "teaching"]

# id, title, domain, structure, parts, anchor (device, use-case name), flow (None = the parts' own variants), what, test.
# CAVEATS: what the reader must know about an idea beyond its labels.
IDEAS = [
    ("B01", "Chip failure finder", "electronics industry", "plate", ["QDL-19"], ("QDL-19", "Failure analysis of integrated circuits"), None,
     "Image the magnetic field of the currents in a powered integrated circuit through its back side to find shorts and broken lines.",
     "Image a test chip with a known open line and see whether the break shows in the current map."),
    ("B02", "Hot-spot thermometer on a power transistor", "energy", "die", ["QDL-20", "QDL-08"], ("QDL-20", "Hot-spot mapping in chips"), "power",
     "Put NV windows, made by the aperture implant, next to the channel of a diamond power switch from the power flow, so the switch reports its own hot spot.",
     "Compare the NV temperature reading with an infrared camera on a switch under load."),
    ("B03", "Nerve-signal sensor", "medicine and life", "module", ["QDL-21", "QDL-28", "QDL-27"], ("QDL-21", "Non-invasive neural recording"), None,
     "Record the magnetic field of firing nerve cells from outside the tissue, with the readout on a CMOS chiplet.",
     "Repeat the published recording on a nerve preparation with the packaged module instead of a lab setup."),
    ("B04", "Thermometer inside living cells", "medicine and life", "nano", ["QDL-20"], ("QDL-20", "Temperature inside living cells"), None,
     "Load nanodiamonds into cells and read the temperature at each particle optically.",
     "Heat a cell sample by a known amount on a stage and check the nanodiamond readings track it."),
    ("B05", "Chemistry of tiny samples", "chemistry and materials", "chip", ["QDL-18", "QDL-22", "QDL-27"], ("QDL-18", "Chemistry of tiny samples"), None,
     "Take NMR (nuclear magnetic resonance) spectra of a droplet on the chip surface, with a hyperpolarizer aiming to raise the signal; transfer of polarization to the sample has not been shown.",
     "Measure a known liquid with and without the hyperpolarizer and compare the signal."),
    ("B06", "Single-protein detector", "chemistry and materials", "chip", ["QDL-18"], ("QDL-18", "Single-protein detection"), None,
     "Detect the nuclear spins of one protein placed on a shallow NV.",
     "Repeat the published detection on a chip made on the ADAMAS traveler."),
    ("B07", "Brighter MRI contrast agent", "medicine and life", "nano", ["QDL-22"], ("QDL-22", "Brighter agents for magnetic resonance imaging (MRI) and NMR"), None,
     "Polarize the diamond particles' own carbon nuclei with their NV centers, so the particles themselves act as a bright agent for MRI (magnetic resonance imaging).",
     "Measure the nuclear polarization of the powder against a thermal reference."),
    ("B08", "Navigation pack without satellites", "earth and navigation", "module", ["QDL-23", "QDL-12", "QDL-28"], ("QDL-23", "Navigation without GPS"), None,
     "Combine a diamond gyroscope with a magnetometer that matches the local magnetic field to a map, for places without GPS (Global Positioning System) signals.",
     "Bench-test the gyroscope's drift on a rate table before any field test."),
    ("B09", "Magnetic survey array", "earth and navigation", "module", ["QDL-12", "QDL-28"], ("QDL-12", "Magnetic anomaly and current sensing"), None,
     "Mount several packaged magnetometers on a frame to map magnetic anomalies in the ground or in a structure.",
     "Map a buried steel object of known size and compare with a commercial magnetometer."),
    ("B10", "Materials under megabar pressure", "chemistry and materials", "culet", ["QDL-24"], ("QDL-24", "Materials at megabar pressure"), None,
     "Image stress and magnetism of a sample squeezed between diamond anvils, from NVs in the culet.",
     "Image the stress field of the empty cell as it is loaded, before adding a sample."),
    ("B11", "Low-noise microwave receiver", "communication", "plate", ["QDL-25"], ("QDL-25", "Low-noise microwave amplifier"), None,
     "Use the room-temperature maser as the first amplifier of a microwave receiver.",
     "Measure the gain and noise of the maser against a calibrated noise source."),
    ("B12", "Benchtop many-body physics", "physics research", "plate", ["QDL-26"], ("QDL-26", "Time crystals and hydrodynamics"), None,
     "Drive a dense NV ensemble with pulse trains to study how many interacting spins behave.",
     "Reproduce a published time-crystal response before trying new pulse sequences."),
    ("B13", "Magnetic data-storage imager", "electronics industry", "tip", ["QDL-17"], ("QDL-17", "Condensed-matter and data-storage imaging"), None,
     "Scan a single-NV tip over a storage medium to image its magnetic bits.",
     "Image a sample with a known bit pattern and compare with magnetic force microscopy."),
    ("B14", "Imager for magnetic bacteria", "medicine and life", "plate", ["QDL-19"], ("QDL-19", "Imaging magnetotactic bacteria"), None,
     "Image the magnetic particles inside living bacteria lying on the plate.",
     "Image a sample of magnetotactic bacteria next to a non-magnetic control strain."),
    ("B15", "Classroom quantum kit", "teaching", "module", ["QDL-28", "QDL-12"], ("QDL-28", "Teaching"), None,
     "A packaged magnetometer students use to see spin resonance and measure a magnetic field.",
     "Run the Course's experiments with the kit and check each one gives the expected resonance."),
    ("B16", "Two-qubit register chip", "computing", "stack", ["QDL-01", "QDL-02", "QDL-03", "QDL-05", "QDL-06", "QDL-08", "QDL-27"],
     ("QDL-03", "Two-qubit gate inside one register"), None,
     "One NV with its nuclear memory on a chip bonded to its CMOS (complementary metal-oxide-semiconductor) control chiplet: a two-qubit register at room temperature.",
     "Run the conditional gate between the electron and the nucleus on the bonded chip."),
    ("B17", "Error-corrected memory cell", "computing", "chip", ["QDL-01", "QDL-02", "QDL-03"], ("QDL-02", "Ancilla for room-temperature error correction"), None,
     "Use nuclear spins next to one NV as ancillas that correct errors on a stored qubit.",
     "Repeat the published error-correction round on an ADAMAS chip."),
    ("B18", "Spin-chain processor", "computing", "chip", ["QDL-10", "QDL-04", "QDL-01"], ("QDL-10", "Wiring a room-temperature processor"), None,
     "Connect distant NV registers through a chain of dark spins, as in the scalable architecture.",
     "First show state transfer along a short chain between two NVs."),
    ("B19", "Room-temperature network node", "communication", "photonic", ["QDL-13", "QDL-09", "QDL-02"], ("QDL-13", "Room-temperature quantum network"), None,
     "Link registers with an optomechanical converter instead of cold photonics.",
     "Show coherent spin-to-mechanics coupling on one node."),
    ("B20", "Cryogenic repeater node", "communication", "photonic", ["QDL-11", "QDL-02", "QDL-09"], ("QDL-11", "Quantum network and repeater"), None,
     "A photonic link node with a nuclear memory: the network route, which works only cold.",
     "Entangle two nodes and store the result in the nuclear memory."),
    ("B21", "Electrically driven single-photon source", "communication", "diode", ["QDL-07"], ("QDL-07", "Electrically driven single-photon source"), None,
     "Drive an NV in a diamond p-i-n diode with current so it emits single photons without a laser.",
     "Measure photon antibunching under electrical drive."),
    ("B22", "Chip-scale magnetometer on CMOS", "electronics industry", "stack", ["QDL-27", "QDL-12"], ("QDL-27", "Chip-scale magnetometer"), None,
     "A diamond plate on a CMOS chip that makes the microwave drive and reads the light.",
     "Reproduce the published chip-scale sensitivity with a diamond made on the ADAMAS sensor route."),
    ("B23", "Field magnetometer", "earth and navigation", "module", ["QDL-28", "QDL-12"], ("QDL-28", "Field magnetometry"), None,
     "A rugged packaged magnetometer for measurements outside the lab.",
     "Log the Earth's field outdoors for a day next to a reference magnetometer."),
]

CAVEATS = {
    "B02": "The use it rests on is itself proposed, and its source images currents, not temperature: no thermal source backs this "
           "idea yet. No library part is the switch; it comes from the power flow.",
    "B11": "The source shows the maser oscillating; use as an amplifier is proposed.",
}


def _dev(d: str) -> dict:
    return qdl.BY_ID[d]


def anchor(idea: dict) -> dict:
    dev, name = idea["anchor"]
    uc = next(u for u in _dev(dev)["use_cases"] if u["name"] == name)
    return {"device": dev, "use": uc["name"], "label": uc["label"], "refs": list(uc["refs"])}


def _part_steps(idea: dict) -> list[str]:
    steps = {s for d in idea["parts"] for s in _dev(d)["route"]["steps"]}
    return [s for s in traveler.ORDER if s in steps]


def extras(idea: dict) -> list[dict]:
    """The parts' written extension steps (route "extra"), which often define the structure: a nanodiamond mill, a tip
    etch, a cavity. Each keeps its own label and sources. A build on a chosen flow uses that flow's steps instead."""
    if idea["flow"]:
        return []
    out, seen = [], set()
    for d in idea["parts"]:
        for x in _dev(d)["route"].get("extra", []):
            if x["id"] not in seen:
                seen.add(x["id"]); out.append({k: x[k] for k in ("id", "after", "title", "label", "refs")})
    return out


def flow_gaps(idea: dict) -> list[str]:
    """Steps the parts need that the chosen flow skips: the work the combination adds to that flow."""
    if not idea["flow"]:
        return []
    skip = set(traveler.VARIANTS[idea["flow"]]["skip"])
    return [s for s in _part_steps(idea) if s in skip]


def route(idea: dict) -> list[str]:
    """The build's steps in order. Without a chosen flow: the union of the parts' traveler steps, with their extension
    steps after the step each follows. With a flow: that flow's steps plus the steps the build adds (flow_gaps)."""
    if idea["flow"]:
        run = set(traveler.ORDER) - set(traveler.VARIANTS[idea["flow"]]["skip"]) | set(flow_gaps(idea))
        return [s for s in traveler.ORDER if s in run]
    out = _part_steps(idea)
    for x in extras(idea):
        k = out.index(x["after"]) + 1 if x["after"] in out else len(out)
        while k < len(out) and out[k].startswith("X"):
            k += 1
        out.insert(k, x["id"])
    return out


def flow_conflicts(idea: dict) -> list[str]:
    """Process-rule violations of the chosen flow once the build adds its steps (traveler.thermal_violations): for example
    a hot hydrogen step after the NV centers exist."""
    return traveler.thermal_violations(idea["flow"], run=set(idea["flow_gaps"])) if idea["flow"] else []


def idea(row) -> dict:
    iid, title, domain, structure, parts, anc, flow, what, test = row
    d = {"id": iid, "title": title, "domain": domain, "structure": structure, "parts": parts, "anchor": anc, "flow": flow,
         "what": what, "first_test": test}
    st = [_dev(p)["status"]["label"] for p in parts]
    d["anchor"] = anchor(d)
    d["flow_gaps"] = flow_gaps(d)
    d["extras"] = extras(d)
    d["route"] = route(d)
    d["caveat"] = CAVEATS.get(iid, "")
    d["flow_conflicts"] = flow_conflicts(d)
    d["atlas"] = sorted({m for p in parts for m in qdl.route_atlas(_dev(p))})
    d["weakest"] = max(st, key=ORDER.index)
    d["cryogenic"] = any(s == "cryogenic" for s in st)
    d["parts_status"] = [{"device": p, "name": _dev(p)["name"], "status": s, "temperature_k": _dev(p)["status"]["temperature_k"]}
                         for p, s in zip(parts, st)]
    d["variants"] = sorted({_dev(p)["route"]["variant"] for p in parts} | ({flow} if flow else set()))
    d["label"] = "proposed"                     # the combination is the ADAMAS idea; nobody has built it as written
    return d


def ideas() -> list[dict]:
    return [idea(r) for r in IDEAS]


def to_json() -> dict:
    return {"ideas": ideas(), "structures": STRUCTURES, "domains": DOMAINS, "order": ORDER}


def document() -> str:
    I = ideas()
    by_dom = "\n".join(f"| {d} | {', '.join(i['id'] + ' ' + i['title'] for i in I if i['domain'] == d)} |" for d in DOMAINS)
    rows = []
    for i in I:
        a = i["anchor"]
        gaps = f" The {i['flow'].replace('_', ' ')} flow skips {', '.join(i['flow_gaps'])}, which this build adds." if i["flow_gaps"] else ""
        if i["flow_conflicts"]:
            gaps += " Then the flow breaks a process rule: " + "; ".join(i["flow_conflicts"]) + " (to solve first)."
        cold = " One part works only at cryogenic temperature." if i["cryogenic"] else ""
        cold += (" " + i["caveat"]) if i["caveat"] else ""
        rows.append(
            f"### {i['id']} · {i['title']}\n\n"
            f"*{i['domain'].capitalize()} · {STRUCTURES[i['structure']].split(':')[0].lower()} · idea: proposed (ADAMAS combination)*\n\n"
            f"{i['what']}{cold}{gaps}\n\n"
            f"- **Rests on:** {a['use']} ({a['device']}, {a['label']}) {' '.join(f'[{r}]' for r in a['refs'])}\n"
            f"- **Parts:** " + "; ".join(f"{p['device']} {p['name']} ({p['status']})" for p in i["parts_status"]) + f"; weakest: {i['weakest']}\n"
            f"- **Route:** {', '.join(i['route']) or 'assembly only'} (traveler variants: {', '.join(i['variants'])})\n"
            + "".join(f"- **Extension step {x['id']}:** {x['title']}, after {x['after']} ({x['label']}) {' '.join(f'[{r}]' for r in x['refs'])}\n" for x in i["extras"])
            + f"- **Machines:** {', '.join(i['atlas']) or '—'}\n"
            f"- **First test:** {i['first_test']}\n")
    structs = "\n".join(f"| {k} | {v} | {sum(i['structure'] == k for i in I)} |" for k, v in STRUCTURES.items())
    return f"""# Build ideas: applications, structures and builds

*Generated by `adamas.ideas` (`python -m adamas.cli build docs`); do not edit by hand. Interactive version:
[Build Ideas](https://normansrule.github.io/adamas-diamond-framework/ideas.html).*

{len(I)} things that can be built from the Device Library's parts, most of them using NV (nitrogen-vacancy) centers in
diamond. Each idea is an ADAMAS combination and is labeled
**proposed**: nobody has built it as written. What it rests on is read from the library, not typed: the use the idea
depends on, with that use's own label and sources; each part's status; the process route (the traveler steps of its
parts); the Atlas machines; and, where a build joins two flows, the traveler steps the chosen flow has to add. The text
gives no numbers of its own; each part's numbers are in the [Device Library](devices/README.md). A demonstrated use
means the use was shown with that part, not that this combination works.

## By domain

| Domain | Ideas |
|---|---|
{by_dom}

## Structures

| Structure | What it is | Ideas |
|---|---|---|
{structs}

## The ideas

{chr(10).join(rows)}
## How to add an idea

Add a row to `IDEAS` in `adamas/ideas.py`: the parts, the use case it rests on (an existing use case of one part, so its
source comes with it), the structure, and a first test. The tests check that every part, use case and step is real.
"""


GOLDEN = Path(__file__).resolve().parent.parent / "web" / "tests" / "ideas_golden.json"


def write(path: str = "docs/IDEAS.md") -> str:
    import json
    Path(path).write_text(document(), encoding="utf-8")
    GOLDEN.write_text(json.dumps(to_json(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return path
