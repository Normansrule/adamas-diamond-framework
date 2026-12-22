"""Build the ADAMAS website (GitHub Pages): landing page, six interactive labs, the explorer, and data files.

    python -m adamas.site [out_dir]              (default: site/)
    python -m adamas.site desktop/site --offline  (libraries and fonts copied in, for the desktop app; needs npm ci in web/)

Static files live in web/. This builder injects the shared <head> into each lab, writes data/site.json from the Python
package (so every number on the site comes from the same cited models), copies the precomputed surface-code data and
the figure images, and renders the explorer. Browser simulations are pure JavaScript modules under web/assets/sim/,
unit-tested with node and, for the DIA-4 emulator, checked against the Verilog on random programs.
"""
from __future__ import annotations
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
MARKER = ".adamas-site"


def site_data() -> dict:
    from . import materials, power, stdcells
    sys.path.insert(0, str(ROOT / "tools"))
    from refs_common import load
    foms = materials.normalized_foms()
    names = {"Si": "Silicon", "4H-SiC": "Silicon carbide", "GaN": "Gallium nitride", "Ga2O3": "Gallium oxide", "Diamond": "Diamond"}
    mats = {k: {"name": names[k], "eg": m.eg_ev, "ec": m.ec_mv_cm, "kappa": m.kappa_w_cmk, "mup": m.mu_p,
                "bfom": round(foms[k]["BFOM"], 1)} for k, m in materials.MATERIALS.items()}
    refs = load()
    pick = [r for r in refs if r.status == "V" and r.locator not in ("book", "report")]
    step = max(1, len(pick) // 64)
    chips = [{"key": r.key, "short": f"{r.authors.split(',')[0].split(';')[0]} et al. ({r.year}), {r.venue}"} for r in pick[::step]][:64]
    data = {
        "numbers": {"bfom": round(foms["Diamond"]["BFOM"]), "kappa_ratio": round(materials.MATERIALS["Diamond"].kappa_w_cmk / materials.MATERIALS["Si"].kappa_w_cmk, 1),
                    "best_bv": max(v["bv_v"] for v in power.MEASURED_DIAMOND.values()), "t2_ms": 1.8, "references": len(refs),
                    "figures": len(list((ROOT / "docs" / "img").glob("fig*.png")))},
        "materials": mats,
        "material_sources": "[sze2006] [kimoto2014] [mishra2008] [pearton2018] [isberg2002] [wort2008] [baliga1982]",
        "references": chips,
        "dia4_layout": None,
    }
    data["power"] = power_data()
    from . import resource
    data["resource"] = resource.table()
    data["resource_models"] = {m: resource.table_for(m) for m in resource.MODELS}
    data["workloads"] = {k: list(v) for k, v in resource.WORKLOADS.items()}; data["rsa_job"] = resource.RSA_JOB
    from . import traveler
    data["traveler"] = traveler.to_json()
    from . import experiments
    data["experiments"] = experiments.to_json()
    from . import uncertainty, validation
    data["validation"] = validation.to_json()
    data["uncertainty"] = uncertainty.to_json()
    from . import decision
    data["decision"] = decision.to_json()
    from . import action
    data["action"] = action.to_json()
    from . import loop
    data["loops"] = loop.to_json()
    from . import build_program
    data["build"] = build_program.to_json()
    from . import qdl
    data["qdl"] = qdl.to_json()
    from . import journey
    data["journey"] = journey.to_json()
    from . import entangle
    data["entangle"] = entangle.to_json()
    from . import retrofit
    data["retrofit"] = retrofit.to_json()
    from . import bloch
    data["bloch"] = bloch.to_json()
    from . import blueprint
    data["blueprint"] = blueprint.to_json()
    from . import ideas
    data["ideas"] = ideas.to_json()
    from . import tapeout
    data["tapeout"] = tapeout.to_json()
    from . import nvseq
    data["nvseq"] = nvseq.to_json()
    net = ROOT / "circuits" / "digital" / "dia4_netlist.v"
    if net.exists():
        sys.path.insert(0, str(ROOT / "circuits" / "digital"))
        import place
        placed, st = place.place(place.parse(net))
        data["dia4_layout"] = {"w": st["core_w_um"], "h": st["core_h_um"], "row": stdcells.ROW_HEIGHT_UM,
                               "cells": [{"n": n, "t": t, "x": round(x, 2), "y": round(y, 2), "w": stdcells.CELLS[t][3] * stdcells.PITCH_UM}
                                         for t, n, _, x, y in placed]}
    return data


def power_data(bv_table: float = 1200.0) -> dict:
    """Per-material inputs for the Power Lab, computed by adamas.converter so the browser uses the Python physics.
    R_on(T) tables are evaluated at a 1200 V class (the diamond ionization factor depends weakly on the drift doping)."""
    import numpy as np
    from . import converter, materials, power
    T = [float(t) for t in np.arange(300, 660, 10)]
    out = {}
    for key, name, measured in [("Si", "Silicon (ideal)", None), ("4H-SiC", "Silicon carbide (ideal)", None), ("GaN", "Gallium nitride (ideal)", None),
                                ("Diamond", "Diamond (bulk-doped drift)", None), ("Diamond", "Diamond (measured 2022 device)", "saha2022")]:
        m = materials.MATERIALS[key]
        if measured:
            pt = power.MEASURED_DIAMOND[measured]
            rsp = pt["ron_mohm_cm2"] * (1000.0 / pt["bv_v"]) ** 2
            F = [converter.ron_temperature_factor(key, t, bv_table, bulk_doped=False) for t in T]
        else:
            rsp = power.ron_sp_mohm_cm2(m, 1000.0, "p" if key == "Diamond" else "n")
            F = [converter.ron_temperature_factor(key, t, bv_table) for t in T]
        out[name] = {"key": key, "measured": measured, "rsp_1kv": rsp, "coss_1kv": converter.coss_sp_f_cm2(m, 1000.0),
                     "t_table": {"T": T, "F": F}, "tjmax_c": converter.TJ_MAX_C[key]}
    return out


def build_course(out: Path, head: str) -> None:
    """Generate web/course pages from adamas.course (single source for pages and notebooks)."""
    import html as H
    from .course import LESSONS, REPO
    d = out / "course"; d.mkdir(exist_ok=True)
    head = head.replace("../assets/", "../assets/")
    cards = "".join(f'''<a class="card reveal" href="lesson-{L["id"]}.html"><span class="tag">Lesson {L["id"]} · {L["minutes"]} min</span><h3>{H.escape(L["title"])}</h3>
      <p>{H.escape(L["objectives"][0])}.</p><span class="go">Start → <span id="badge{L["id"]}" style="color:var(--mute);font-weight:400;margin-left:8px"></span></span></a>''' for L in LESSONS)
    ids = [L["id"] for L in LESSONS]
    (d / "index.html").write_text(f'''<!doctype html><html lang="en" data-base=".."><head>{head}<title>Course · ADAMAS</title></head><body><main class="wrap">
<section class="block" style="padding:60px 0 10px"><h1 style="font-size:clamp(34px,5vw,60px)">Diamond chips, <span class="grad">in eight lessons</span></h1>
<p class="lead">From "why diamond?" to "how big is the machine?". Each lesson has objectives, readings, a lab task, a notebook you can run in your browser, and a four-question check. About seven hours in total; suitable for self-study or a one-month module.</p>
<div id="progress" class="card" style="margin-top:20px"></div></section>
<div class="bento" style="grid-template-columns:repeat(3,1fr)">{cards}</div>
<section class="block"><div class="card"><h3>For instructors</h3><p>Notebooks live in <a href="{REPO}/tree/main/notebooks">notebooks/</a> and open in Google Colab or GitHub Codespaces. Every quiz answer cites a source in the repository's reference database; the lesson content is one Python file, <a href="{REPO}/blob/main/adamas/course.py">adamas/course.py</a>, so it is easy to fork and adapt.</p></div></section>
</main><script type="module">import {{ boot }} from '../assets/site.js'; import {{ progressBar }} from '../assets/course.js'; boot('Course'); progressBar(document.getElementById('progress'), {json.dumps(ids)});</script></body></html>''', encoding="utf-8")
    for L in LESSONS:
        colab = f"https://colab.research.google.com/github/Normansrule/adamas-diamond-framework/blob/main/notebooks/lesson_{L['id']}.ipynb"
        prev = f'<a class="btn" href="lesson-{L["id"] - 1}.html">← Lesson {L["id"] - 1}</a>' if L["id"] > 1 else '<a class="btn" href="index.html">← Course</a>'
        nxt = f'<a class="btn primary" href="lesson-{L["id"] + 1}.html">Lesson {L["id"] + 1} →</a>' if L["id"] < len(LESSONS) else '<a class="btn primary" href="index.html">Finish ✓</a>'
        reads = "".join(f'<li><a href="{REPO}/blob/main/{p}">{H.escape(t)}</a></li>' for t, p in L["read"])
        code = H.escape("\n\n".join(L["code"]))
        (d / f"lesson-{L['id']}.html").write_text(f'''<!doctype html><html lang="en" data-base=".."><head>{head}<title>Lesson {L["id"]}: {H.escape(L["title"])} · ADAMAS</title></head><body><main class="wrap" style="max-width:920px">
<section class="block" style="padding:50px 0 10px"><h1 style="font-size:clamp(32px,4.5vw,54px)">{H.escape(L["title"])}</h1>
<canvas class="mini" data-mini="{ {1: "lattice", 2: "power", 3: "ring", 4: "rabi", 5: "stack", 6: "machine", 7: "fab", 8: "qec"}.get(L["id"], "lattice") }" style="height:110px;margin:6px 0 14px"></canvas>
<div class="card"><h3>You will be able to</h3><ul>{"".join(f"<li>{H.escape(o)}</li>" for o in L["objectives"])}</ul></div></section>
<div class="card" style="margin:14px 0"><span class="tag gold">1 · Read</span><ul>{reads}</ul></div>
<div class="card" style="margin:14px 0"><span class="tag">2 · Play</span><p style="color:var(--ink)">{H.escape(L["lab"][1])}</p><a class="btn primary" href="../{L["lab"][0]}">Open the lab →</a></div>
<div class="card" style="margin:14px 0"><span class="tag violet">3 · Compute</span><p>The same physics in Python. Run it in your browser with Colab, or locally after <code>pip install -e .</code></p>
<div class="term" style="margin:10px 0"><pre>{code}</pre></div><a class="btn" href="{colab}">Open notebook in Colab</a></div>
<div class="card" style="margin:14px 0"><span class="tag red">4 · Check</span><div id="quiz"></div></div>
<div style="display:flex;justify-content:space-between;margin:24px 0 60px">{prev}{nxt}</div>
</main><script type="module">import {{ boot }} from '../assets/site.js'; import {{ quiz }} from '../assets/course.js'; import {{ minis }} from '../assets/minis.js'; boot('Course'); minis();
quiz(document.getElementById('quiz'), {L["id"]}, {json.dumps(L["quiz"], ensure_ascii=False)});</script></body></html>''', encoding="utf-8")


def gallery_items() -> list[dict]:
    """Every figure and animation with the first line of the function that draws it as its caption."""
    import ast
    import re
    caps = {}
    for f in ["figures.py", "figures_expert.py", "figures_apps.py", "animations.py", "build_program.py", "bloch.py", "blueprint.py"]:
        src = (ROOT / "adamas" / f).read_text(encoding="utf-8")
        for node in ast.parse(src).body:
            if isinstance(node, ast.FunctionDef):
                m = re.search(r'"((?:fig\d\d|anim)_\w+\.(?:png|gif))"', ast.get_source_segment(src, node) or "")
                if m:
                    caps[m.group(1)] = (ast.get_docstring(node) or "").split("\n")[0]
    items = []
    for p in sorted((ROOT / "docs" / "img").glob("fig*.png")) + sorted((ROOT / "docs" / "img").glob("anim_*.gif")):
        pretty = p.stem.split("_", 1)[1].replace("_", " ").capitalize()
        cap = caps.get(p.name) or pretty
        items.append({"src": f"img/{p.name}", "kind": "animation" if p.suffix == ".gif" else "figure", "caption": cap, "title": pretty})
    return items


def build_gallery(out: Path) -> None:
    import html as H
    items = gallery_items()
    tiles = "".join(f'''<figure class="tile" id="{Path(i["src"]).stem}" data-kind="{i["kind"]}" data-text="{H.escape((i["title"] + " " + i["caption"]).lower())}" tabindex="0" role="button" aria-label="Enlarge: {H.escape(i["title"])}">
      <img loading="lazy" src="{i["src"]}" alt="{H.escape(i["title"])}"><figcaption><b>{H.escape(i["title"])}</b><span>{H.escape(i["caption"])}</span></figcaption></figure>''' for i in items)
    n_fig = sum(i["kind"] == "figure" for i in items); n_anim = len(items) - n_fig
    (out / "gallery.html").write_text(f'''<!doctype html><html lang="en" data-base="."><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="stylesheet" href="assets/style.css"><title>Gallery · ADAMAS</title>
<style>.masonry{{columns:3 320px;column-gap:16px;margin-top:24px}}.tile{{break-inside:avoid;margin:0 0 16px;background:var(--glass);border:1px solid var(--line);border-radius:16px;overflow:hidden;cursor:zoom-in;transition:transform .25s,border-color .25s}}
.tile:hover,.tile:focus-visible{{transform:translateY(-3px);border-color:rgba(111,243,255,.4)}}@media (prefers-reduced-motion:reduce){{.tile,.tile:hover{{transition:none;transform:none}}}}.tile img{{width:100%;display:block;background:#fff}}.tile figcaption{{padding:10px 12px;font-size:13px;color:var(--mute)}}.tile figcaption b{{display:block;color:var(--ink);font-size:14px;margin-bottom:3px}}
.tile[hidden]{{display:none}}#lb{{position:fixed;inset:0;background:rgba(3,5,10,.92);display:none;align-items:center;justify-content:center;z-index:100;flex-direction:column;padding:24px}}#lb.on{{display:flex}}#lb img{{max-width:95vw;max-height:80vh;border-radius:10px;background:#fff}}#lb p{{color:var(--ink);max-width:900px;text-align:center}}</style></head><body>
<main class="wrap"><section class="block" style="padding:60px 0 10px"><h1 style="font-size:clamp(34px,5vw,60px)">Every figure, <span class="grad">every animation</span></h1>
<p class="lead">{n_fig} figures and {n_anim} animations, all regenerated from code by <code>make figures animations</code>. Click any tile to enlarge it; each caption names the model and sources.</p>
<div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center"><div class="seg" id="kind"><button class="on" data-k="all">All</button><button data-k="figure">Figures</button><button data-k="animation">Animations</button></div>
<input type="text" id="q" placeholder="Search: qubit, heat, wafer, surface code…" style="max-width:340px"></div></section>
<div class="masonry" id="grid">{tiles}</div></main><div id="lb" role="dialog" aria-modal="true" aria-label="Enlarged figure" tabindex="-1"><img id="lbImg" alt=""><p id="lbCap"></p><button class="btn small" id="lbClose" type="button">Close</button><p style="color:var(--mute);font-size:13px">Click anywhere or press Esc to close</p></div>
<script type="module">import {{ boot }} from './assets/site.js'; boot('Gallery');
const $ = id => document.getElementById(id); let kind = 'all';
function filter() {{ const q = $('q').value.toLowerCase().trim(); document.querySelectorAll('.tile').forEach(t => t.hidden = !((kind === 'all' || t.dataset.kind === kind) && (!q || t.dataset.text.includes(q)))); }}
$('kind').onclick = e => {{ const b = e.target.closest('button'); if (!b) return; kind = b.dataset.k; $('kind').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); filter(); }};
$('q').oninput = filter;
let opener = null;
function openLb(t) {{ opener = t; $('lbImg').src = t.querySelector('img').src; $('lbImg').alt = t.querySelector('b').textContent; $('lbCap').textContent = t.querySelector('figcaption').innerText; $('lb').classList.add('on'); $('lbClose').focus(); }}
function closeLb() {{ if (!$('lb').classList.contains('on')) return; $('lb').classList.remove('on'); opener?.focus(); }}
document.querySelectorAll('.tile').forEach(t => {{ t.onclick = () => openLb(t); t.onkeydown = e => {{ if (e.key === 'Enter' || e.key === ' ') {{ e.preventDefault(); openLb(t); }} }}; }});
$('lb').onclick = closeLb;
if (window.location && window.location.hash) {{ const t = document.getElementById(window.location.hash.slice(1)); if (t) {{ t.scrollIntoView({{ block: 'center' }}); t.click(); }} }} addEventListener('keydown', e => {{ if (e.key === 'Escape') closeLb(); if (e.key === 'Tab' && $('lb').classList.contains('on')) {{ e.preventDefault(); $('lbClose').focus(); }} }});
</script></body></html>''', encoding="utf-8")


PAGES = [  # (title, href, kind, description) for the search index; labs and tools mirror web/assets/site.js NAV
    ("Home", "index.html", "page", "diamond chips from wafer to qubit, overview, key findings, choose your path"),
    ("Course", "course/index.html", "page", "eight lessons, notebooks, quizzes"), ("Explorer", "explorer.html", "page", "every equation in nine live panels, guided tour"),
    ("Equations in Action", "action.html", "page", "fourteen equations animated with live sliders, plugged-in numbers, experiments, play, tour"),
    ("Get the app", "download.html", "page", "desktop app download Windows macOS Linux, install offline web app, adamas app"),
    ("Gallery", "gallery.html", "page", "all figures and animations"), ("Glossary", "glossary.html", "page", "acronyms and terms"),
    ("Process Traveler", "process.html", "page", "20 cleanroom steps, run log, safety, cross-sections, hydrogen termination, ALD, gold"),
    ("Experiments", "experiments.html", "page", "ten experiments US$100 and up, parts, prices, 3-D apparatus, ODMR kit"),
    ("Data Lab", "datalab.html", "page", "fit CSV data: ODMR, Rabi, Ramsey, echo, Arrhenius, transistor, g2"),
    ("Device Library", "devices.html", "page", "Quantum Device Library: 28 room-temperature diamond devices, gates, entanglement, use cases, figures of merit, build route, pass/fail checks"),
    ("Build Ideas", "ideas.html", "page", "applications, structures and builds made from Device Library parts: medicine, chips, energy, navigation, chemistry, computing, teaching; route, machines, first test"),
    ("Tapeout", "tapeout.html", "page", "what a diamond NV quantum-circuit tapeout takes: diamond plates, process design kit, foundry access, shuttle, CMOS readout and control chip, Tiny Tapeout, EUROPRACTICE, costs"),
    ("Blueprint", "blueprint.html", "page", "blueprint schematic of the qubit tile: control chiplet, register cells, links, cross-section, parts list, not to scale"),
    ("Fab Journey", "journey.html", "page", "build step by step at four scopes: kitchen table, teaching lab, cleanroom qubit pair, wafer scale; parts, cross-sections, checkpoints, safety, print to PDF"),
    ("Build program", "build.html", "page", "phases P0 to P8, decision gates, P1 magnetometer and thermometer, simulated kits"),
    ("Confidence", "confidence.html", "page", "validation matrix, uncertainty, Monte Carlo, tornado, Sobol, value of information, what to measure next"),
    ("Preprint (PDF)", "paper/adamas.pdf", "page", "paper, results, references"), ("Talk (PDF)", "paper/talk.pdf", "page", "12 slides"), ("Talk", "talk.html", "page", "12 animated slides, speaker notes, all-slides overview, full screen, converted from the PDF talk's source"), ("Poster (PDF)", "paper/poster.pdf", "page", "A0 poster"),
    ("Lattice Lab", "labs/lattice.html", "lab", "crystal, NV center, magnet, ODMR lines"), ("Heat Race", "labs/heat.html", "lab", "thermal conductivity, hot spot, silicon vs diamond"),
    ("Wafer Lab", "labs/wafer.html", "lab", "yield, defects, dies per wafer, Poisson, Murphy"), ("Fab Walkthrough", "labs/fab.html", "lab", "process, layers, cleanroom"),
    ("Transistor Lab", "labs/transistor.html", "lab", "I-V curves, inverter, ring oscillator, SPICE"), ("Power Lab", "labs/power.html", "lab", "EV inverter, switch loss, SiC, GaN"),
    ("Diamond CPU", "labs/cpu.html", "lab", "DIA-4 processor, assembly, emulator, Verilog"), ("Qubit Lab", "labs/qubit.html", "lab", "Bloch sphere, Rabi, Ramsey, echo"),
    ("Photon Lab", "labs/photon.html", "lab", "optical cycle, fluorescence, readout contrast, measured contrast"), ("Addressing Lab", "labs/addressing.html", "lab", "two NV centers in one laser spot, spectral addressing, field gradient, crosstalk, Airy spot"), ("Gate Bias Lab", "labs/bias.html", "lab", "CZ versus CNOT, noise bias, Pauli propagation, XZZX, hook errors"), ("Entanglement Lab", "labs/entangle.html", "lab", "entanglement communication, no-communication theorem, no faster-than-light signaling, teleportation needs classical bits, Bell CHSH test, NV quantum network Delft"), ("Break the Code", "labs/qec.html", "lab", "surface code, error correction, decoder"),
    ("Machine Builder", "labs/machine.html", "lab", "resource estimate, qubits, runtime, code distance"), ("The Chip Stack", "labs/stack.html", "lab", "architecture, layers"),
    ("Who is building it", "labs/globe.html", "lab", "globe, labs, companies"),
]


def search_index() -> list[dict]:
    from . import experiments, glossary, traveler
    from .course import LESSONS
    items = [{"title": t, "href": h, "kind": k, "text": d} for t, h, k, d in PAGES]
    items += [{"title": f"{k}: {v['full']}", "href": f"glossary.html#{k}", "kind": "term", "text": v["def"]} for k, v in glossary.to_json().items()]
    items += [{"title": i["title"], "href": f"gallery.html#{Path(i['src']).stem}", "kind": "figure", "text": i["caption"]} for i in gallery_items()]
    items += [{"title": f"{e['id']} · {e['title']}", "href": "experiments.html", "kind": "experiment", "text": e["goal"]} for e in experiments.EXPERIMENTS]
    items += [{"title": f"{s['id']} · {s['title']}", "href": "process.html", "kind": "step", "text": s["why"]} for s in traveler.STEPS]
    from . import action
    items += [{"title": f"Equation: {s['title']}", "href": f"action.html#{s['id']}", "kind": "equation", "text": s["tagline"] + " " + s["tex"]} for s in action.SCENES]
    items += [{"title": f"Lesson {L['id']}: {L['title']}", "href": f"course/lesson-{L['id']}.html", "kind": "lesson", "text": "; ".join(L["objectives"])} for L in LESSONS]
    return items


def findings(N: dict | None = None) -> dict:
    """Headline numbers for the landing page, from the same generator as the preprint."""
    from . import paper
    N = N if N is not None else paper.numbers()
    return {k: N[k] for k in ("BFOMratio", "KappaRatio", "UncPowerPfifty", "UncPowerPten", "UncPowerPninety", "FcohPublished", "qForSixtySeven", "FcohLow", "FcohHigh",
                              "PowerRatioRoom", "PowerRatioHot", "UncPowerHotPfifty", "FionDriftPct", "ThrXZZXUpper", "EtaCnot", "RSAStepsCal", "RSAYearsToffoli",
                              "ThrXZZXBias", "ThrCSSBias", "RSADieMm", "RSAYears", "UncQPten", "UncQPninety", "RSAQubitsMCSSBiased", "RSAQubitsMXZZX", "RSAYearsXZZX", "SobolMobility", "SobolField", "SobolReadout", "ValChecks", "ValPass", "NumRefs", "NumFigures")}


def build_glossary_page(out: Path) -> None:
    import html as H
    from . import glossary
    rows = "".join(f'''<div class="gterm" id="{H.escape(k)}" data-text="{H.escape((k + ' ' + v['full'] + ' ' + v['def']).lower())}"><b>{H.escape(k)}</b><span><i>{H.escape(v["full"])}</i> · {H.escape(v["def"])}</span></div>'''
                   for k, v in sorted(glossary.to_json().items(), key=lambda kv: kv[0].lower()))
    (out / "glossary.html").write_text(f'''<!doctype html><html lang="en" data-base="."><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="stylesheet" href="assets/style.css"><title>Glossary · ADAMAS</title><style>.gterm{{display:grid;grid-template-columns:110px 1fr;gap:14px;padding:12px 4px;border-bottom:1px solid var(--line)}}
.gterm b{{font:700 15px var(--mono);color:var(--teal)}}.gterm i{{color:var(--ink);font-style:normal;font-weight:600}}.gterm span{{color:var(--mute)}}.gterm:target{{background:rgba(45,226,230,.1);border-radius:10px}}.gterm[hidden]{{display:none}}</style></head><body>
<main class="wrap"><section class="block" style="padding:60px 0 20px"><h1 style="font-size:clamp(34px,5vw,60px)">Every acronym, <span class="grad">spelled out</span></h1>
<input type="text" id="q" placeholder="Filter terms…" style="max-width:360px"></section><div class="card" id="list">{rows}</div></main>
<script type="module">import {{ boot }} from './assets/site.js'; boot('Glossary');
const q = document.getElementById('q'); q.oninput = () => document.querySelectorAll('.gterm').forEach(t => t.hidden = !t.dataset.text.includes(q.value.toLowerCase().trim()));</script></body></html>''', encoding="utf-8")


# Libraries the pages load from CDNs. An offline build (the desktop app) copies them from web/node_modules (npm ci in web/)
# and rewrites every reference, so the app never needs the network.
VENDOR = [  # (CDN prefix, path under web/node_modules, destination under vendor/, is a directory)
    ("https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js", "three/build/three.module.js", "three/three.module.js", False),
    ("https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/", "three/examples/jsm", "three/jsm/", True),
    ("https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js", "gsap/dist/gsap.min.js", "gsap/gsap.min.js", False),
    ("https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/ScrollTrigger.min.js", "gsap/dist/ScrollTrigger.min.js", "gsap/ScrollTrigger.min.js", False),
    ("https://cdn.jsdelivr.net/npm/animejs@4.5.0/dist/bundles/anime.esm.min.js", "animejs/dist/bundles/anime.esm.min.js", "anime/anime.esm.min.js", False),
    ("https://cdn.plot.ly/plotly-2.35.2.min.js", "plotly.js-dist-min/plotly.min.js", "plotly/plotly.min.js", False),
]
JSM_DIRS = ("controls", "postprocessing", "shaders")
FONT_CSS = [("https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;600&family=STIX+Two+Text:ital,wght@0,400;0,500;1,400;1,500&display=swap"), ("https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap"),
            ("https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&family=JetBrains+Mono&display=swap")]


def vendor(out: Path) -> list[str]:
    """Copy CDN libraries and fonts into out/vendor and point every page at them. Returns what was copied."""
    import re
    nm = WEB / "node_modules"
    missing = [src for _, src, _, _ in VENDOR if not (nm / src).exists()]
    if missing:
        raise SystemExit(f"offline build needs the web libraries: cd web && npm ci   (missing {', '.join(missing)})")
    v = out / "vendor"
    for _, src, dst, is_dir in VENDOR:
        if is_dir:
            for sub in JSM_DIRS:
                shutil.copytree(nm / src / sub, v / dst / sub, dirs_exist_ok=True)
        else:
            (v / dst).parent.mkdir(parents=True, exist_ok=True); shutil.copy(nm / src, v / dst)
    css = []
    fonts = (("Inter", "@fontsource/inter", (300, 400, 500, 600, 700, 800), ("normal",)), ("JetBrains Mono", "@fontsource/jetbrains-mono", (400, 600), ("normal",)),
             ("STIX Two Text", "@fontsource/stix-two-text", (400, 500), ("normal", "italic")))     # math symbols in the equation panels
    for fam, pkg, weights, styles in fonts:
        for wgt in weights:
            for sty in styles:
                f = nm / pkg / "files" / f"{pkg.split('/')[1]}-latin-{wgt}-{sty}.woff2"
                if f.exists():
                    (v / "fonts").mkdir(parents=True, exist_ok=True); shutil.copy(f, v / "fonts" / f.name)
                    css.append(f"@font-face{{font-family:'{fam}';font-style:{sty};font-weight:{wgt};font-display:swap;src:url({f.name}) format('woff2')}}")
    (v / "fonts").mkdir(parents=True, exist_ok=True); (v / "fonts" / "fonts.css").write_text("\n".join(css) + "\n", encoding="utf-8")
    for p in list(out.rglob("*.html")) + list(out.rglob("*.css")) + list((out / "assets").rglob("*.js")):
        if "vendor" in p.parts:
            continue
        s = p.read_text(encoding="utf-8"); t = s
        for cdn, _, dst, _ in VENDOR:
            t = t.replace(cdn, "/vendor/" + dst)
        for f in FONT_CSS:
            t = t.replace(f, "/vendor/fonts/fonts.css")
        t = re.sub(r'<link[^>]+fonts\.googleapis\.com[^>]*>', '<link rel="stylesheet" href="/vendor/fonts/fonts.css">', t)
        if t != s:
            p.write_text(t, encoding="utf-8")
    return sorted(str(x.relative_to(out)) for x in v.rglob("*") if x.is_file())


def add_app_meta(out: Path) -> None:
    """Every page links the web-app manifest and icons, so any page can be installed as an app."""
    from . import __version__, icons
    icons.write_web_icons(out / "assets" / "icons")
    for p in out.rglob("*.html"):
        if "vendor" in p.parts:
            continue
        rel = "/".join([".."] * (len(p.relative_to(out).parts) - 1)) or "."
        s = p.read_text(encoding="utf-8")
        if 'rel="manifest"' in s or "<head>" not in s:
            continue
        meta = (f'<link rel="manifest" href="{rel}/manifest.webmanifest"><meta name="theme-color" content="#05070d">'
                f'<link rel="icon" type="image/png" href="{rel}/assets/icons/icon-192.png"><link rel="apple-touch-icon" href="{rel}/assets/icons/apple-touch-icon.png">')
        p.write_text(s.replace("<head>", "<head>" + meta, 1), encoding="utf-8")
    sw = out / "sw.js"
    if sw.exists():
        sw.write_text(sw.read_text(encoding="utf-8").replace("__ADAMAS_VERSION__", __version__), encoding="utf-8")


def build(out: str | Path = "site", offline: bool = False) -> Path:
    from . import explorer
    out = Path(out)
    if out.exists():
        safe = not any(out.iterdir()) or (out / MARKER).exists() or ((out / "index.html").exists() and (out / "data" / "site.json").exists())
        if not safe:   # never delete a folder that is not an ADAMAS site build
            raise SystemExit(f"refusing to replace {out}: it is not empty and is not an ADAMAS site build")
        shutil.rmtree(out)
    shutil.copytree(WEB, out, ignore=shutil.ignore_patterns("tests", "_head.txt", "node_modules"))
    head = (WEB / "labs" / "_head.txt").read_text(encoding="utf-8")
    for page in (out / "labs").glob("*.html"):
        page.write_text(page.read_text(encoding="utf-8").replace("<!--HEAD-->", head), encoding="utf-8")
    (out / "data").mkdir(exist_ok=True)
    (out / "data" / "site.json").write_text(json.dumps(site_data()), encoding="utf-8")
    from . import glossary
    (out / "data" / "glossary.json").write_text(json.dumps(glossary.to_json()), encoding="utf-8")
    for name in ("adamas.pdf", "talk.pdf", "poster.pdf"):
        pdf = ROOT / "paper" / name
        if pdf.exists():
            (out / "paper").mkdir(exist_ok=True); shutil.copy(pdf, out / "paper" / name)
    ex = ROOT / "docs" / "data" / "examples"
    if ex.exists():
        shutil.copytree(ex, out / "data" / "examples")
    sm = ROOT / "docs" / "data" / "surface_map.json"
    if sm.exists():
        shutil.copy(sm, out / "data" / "surface_map.json")
    shutil.copytree(ROOT / "docs" / "img", out / "img")
    html = explorer.build_html().replace('<a href="https://github.com/Normansrule/adamas-diamond-framework">Repository</a>',
                                         '<a href="index.html">← ADAMAS home</a><a href="https://github.com/Normansrule/adamas-diamond-framework">Repository</a>')
    (out / "explorer.html").write_text(html, encoding="utf-8")
    build_course(out, head)
    build_gallery(out)
    build_glossary_page(out)
    (out / "data" / "search.json").write_text(json.dumps(search_index()), encoding="utf-8")
    from . import paper, talk
    N = paper.numbers()                                   # one computation for the landing page and the talk
    (out / "data" / "findings.json").write_text(json.dumps(findings(N)), encoding="utf-8")
    (out / "data" / "talk.json").write_text(json.dumps(talk.deck(N), ensure_ascii=False), encoding="utf-8")
    (out / ".nojekyll").write_text("")
    (out / MARKER).write_text("built by adamas.site; safe to delete\n")
    add_app_meta(out)
    if offline:
        vendor(out)
        (out / "data" / "build.json").write_text(json.dumps({"offline": True}), encoding="utf-8")
    return out


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    p = build(args[0] if args else ROOT / "site", offline="--offline" in sys.argv)
    print("built", p, sum(1 for _ in p.rglob("*")), "files")
