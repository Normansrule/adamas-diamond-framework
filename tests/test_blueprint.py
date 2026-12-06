"""Blueprint sheets (adamas.blueprint): drawn from real Device Library entries, legible, and honest about scale."""
import json
import math
import re
import sys
from pathlib import Path

import pytest

from adamas import blueprint as bp, coupling, qdl

ROOT = Path(__file__).resolve().parent.parent
S1, S2 = bp.sheet1(), bp.sheet2()
DEV = {d["id"]: d for d in qdl.DEVICES}


def test_every_block_and_wire_is_a_real_device_with_its_own_status():
    for sheet in (S1, S2):
        for item in sheet["blocks"] + sheet.get("wires", []):
            if item.get("device"):
                assert item["device"] in DEV
                assert item["status"] == DEV[item["device"]]["status"]["label"]
                if item.get("badge"):
                    assert item["badge"] == bp.BADGE[item["status"]]
    labels = {b["id"]: b for b in S1["blocks"]}
    assert "CRYOGENIC ONLY (4 K)" in labels["photonic"]["lines"] and DEV["QDL-11"]["status"]["temperature_k"] == 4
    for bid in ("opto", "phonon", "magnon", "nuclear"):
        assert labels[bid]["status"] == "proposed"
    wired = {w["device"] for w in S1["wires"] if w["device"]}
    assert {"QDL-03", "QDL-04", "QDL-10"} <= wired
    for bid in bp.DESIGN:                       # parts no library entry covers are ADAMAS design, badged proposed
        assert labels[bid]["device"] is None and labels[bid]["badge"] == "P" and "(ADAMAS design)" in labels[bid]["lines"]
    assert labels["light"]["device"] is None and "QDL-28" not in {r["device"] for r in S1["parts"]}


def test_signal_paths_are_physical():
    by = {(w["from"], w["to"]): w for w in S1["wires"]}
    assert by[("coll", "pd")]["kind"] == "red"          # light goes to the photodiode
    assert by[("pcel", "amp")]["kind"] == "dc"           # photocurrent goes to an amplifier
    assert by[("light", "reset")]["kind"] == "green"
    assert by[("syn", "mw")]["kind"] == "mw" and "RF" in " ".join(by[("mw", "cellB")]["label"])  # RF reaches the nuclei
    for cell in ("cellA", "cellB"):
        assert by[("mw", cell)]["kind"] == "mw"
    for b in ("reset", "elec"):
        assert by[(b, "reg")]
    for b in ("pcel", "coll"):
        assert by[("reg", b)]
    assert by[("cellB", "links")]["kind"] == "link"


def test_layout_is_legible():
    for sheet in (S1, S2):
        assert bp.overlaps(sheet) == []
        for b in sheet["blocks"]:
            assert 10 <= b["x"] and b["x"] + b["w"] <= bp.W - 10 and 10 <= b["y"] and b["y"] + b["h"] <= bp.H - 10, b["id"]
            tb = bp.title_block(sheet)
            assert not (b["x"] < tb["x"] + tb["w"] and tb["x"] < b["x"] + b["w"] and b["y"] < tb["y"] + tb["h"] and tb["y"] < b["y"] + b["h"]), b["id"]
    assert bp.wire_hits(S1) == []
    assert bp.shared_segments(S1) == []
    assert bp.false_junctions(S1) == []
    assert bp.label_clashes(S1) == [] and bp.label_clashes(S2) == []
    assert bp.text_overflow(S1) == [] and bp.text_overflow(S2) == []
    assert len(bp.crossings(S1)) <= 4               # plain crossings only, drawn without a dot; keep them few


def _on_edge(p, b):
    x, y = p
    on_v = (math.isclose(x, b["x"]) or math.isclose(x, b["x"] + b["w"])) and b["y"] <= y <= b["y"] + b["h"]
    on_h = (math.isclose(y, b["y"]) or math.isclose(y, b["y"] + b["h"])) and b["x"] <= x <= b["x"] + b["w"]
    return on_v or on_h


def test_wires_start_and_end_on_their_blocks_and_turn_only_at_right_angles():
    by = {b["id"]: b for b in S1["blocks"]}
    for w in S1["wires"]:
        assert _on_edge(w["points"][0], by[w["from"]]), (w["from"], w["points"][0])
        assert _on_edge(w["points"][-1], by[w["to"]]), (w["to"], w["points"][-1])
        for (x0, y0), (x1, y1) in zip(w["points"], w["points"][1:]):
            assert x0 == x1 or y0 == y1


def test_parts_list_numbers_come_from_the_device_library_and_cite_real_sources():
    sys.path.insert(0, str(ROOT / "tools"))
    from refs_common import load
    keys = {r.key for r in load()}
    on_sheet = {i["device"] for i in S1["blocks"] + S1["wires"] if i.get("device")}
    assert {r["device"] for r in S1["parts"]} == on_sheet
    for r in S1["parts"]:
        for ref in r["refs"]:
            if ref.startswith("adamas."):
                assert (ROOT / "adamas" / (ref.split(".")[1] + ".py")).exists()
            else:
                assert ref in keys, ref
        k = bp.KEY_FOM.get(r["device"])
        if k:
            c = DEV[r["device"]]["fom"][k]["current"]
            assert c["label"] in r["key"]
    assert next(r for r in S1["parts"] if r["device"] == "QDL-01")["key"].startswith("Single-qubit gate fidelity: 0.999952")


def test_cross_section_dimensions_are_computed():
    lo, hi = S2["depth_nm"]
    from adamas.traveler import STEPS
    energy = dict((k, v) for k, v, _ in next(s for s in STEPS if s["id"] == "S06")["params"])["Energy"]
    e0, e1 = S2["implant_kev"]
    assert energy.startswith(f"{e0:g} to {e1:g} keV")
    assert (lo, hi) == (coupling.implant_rule_of_thumb(e0)[0], coupling.implant_rule_of_thumb(e1)[0])
    assert S2["r_max_nm"] == pytest.approx(qdl.r_max_nm())
    texts = " ".join(d["text"] for d in S2["dims"])
    assert f"{lo:.1f} to {hi:.0f} nm" in texts and f"{qdl.r_max_nm():.1f} nm" in texts
    depth = next(d for d in S2["dims"] if d["id"] == "depth")
    cap = next(b for b in S2["blocks"] if b["id"] == "cap")
    assert depth["y0"] == cap["y"]                  # measured from the diamond surface, not the passivation
    assert "[pezzagna2010]" in depth["note"] and "Stopping and Range of Ions in Matter" in depth["note"]
    sig = next(b for b in S2["blocks"] if b["id"] == "sig")
    assert all(not (sig["x"] <= n["x"] <= sig["x"] + sig["w"]) for n in S2["nvs"])  # NVs beside, not under, the gold
    assert "REGISTER PAIR" in S2["title"]
    for d in S2["dims"]:
        assert re.search(r"adamas\.\w+", d["note"])
    assert [b["id"] for b in S2["blocks"] if b["kind"] == "layer"] == ["cmos", "bond", "sub", "cap", "ox"]


def test_every_sheet_says_it_is_not_to_scale_and_claims_no_superconducting_parity():
    for sheet in (S1, S2):
        rows = dict(bp.title_block(sheet)["rows"])
        assert rows["SCALE"] == "NOT TO SCALE" and rows["REVISION"].startswith("v")
    doc = bp.document()
    page = (ROOT / "web" / "blueprint.html").read_text(encoding="utf-8")
    assert "not to scale" in doc and "superconducting" not in doc.lower() and "superconducting" not in page.lower()
    for term in ("complementary metal-oxide-semiconductor", "nitrogen-vacancy (NV)", "controlled-NOT (CNOT)", "radio-frequency (RF)"):
        assert term in doc
    assert "has not been built" in doc and "has not been built" in page


def test_generated_document_and_golden_are_current():
    assert (ROOT / "docs" / "BLUEPRINT.md").read_text(encoding="utf-8") == bp.document()
    assert json.loads(bp.GOLDEN.read_text(encoding="utf-8")) == json.loads(json.dumps(bp.golden(), ensure_ascii=False))


def test_figures_render(tmp_path):
    for p in (bp.figure(tmp_path), bp.section_figure(tmp_path)):
        assert p.exists() and p.stat().st_size > 20000


def test_layer_thicknesses_come_from_the_traveler_steps_that_make_them():
    from adamas.traveler import STEPS
    step = {s["id"]: s for s in STEPS}
    rows = {t["id"]: t for t in S2["thicknesses"]}
    assert set(rows) == {b["id"] for b in S2["blocks"]}          # every layer and metal has a row
    for t in rows.values():
        if t["step"] is None:
            assert t["nm"] is None and t["reason"] and t["label"] == "thickness not in the traveler"
            continue
        params = step[t["step"]]["params"]
        if t["id"] == "ox":                                       # the text is the traveler's, verbatim
            assert [(o["option"], o["text"]) for o in t["options"]] == [(k, v) for k, v, _ in params if k.startswith("Option")]
        else:
            key = bp._THICK[t["id"]][1]
            assert t["text"] == next(v for k, v, _ in params if k == key)
        for n in t["nm"]:
            assert n > 0
        for r in t["refs"]:                                       # sources are the traveler's own
            assert any(f"[{r}]" in src for _, _, src in params)
        assert t["example"] == ("for example" in t["text"])
        if t["example"]:
            assert "example" in t["label"] and "example" in t["nm_text"]
    assert rows["cap"]["nm"] == [50.0, 100.0] and rows["cap"]["step"] == "S03"
    assert rows["gate"]["nm"] == [90.0, 90.0] and rows["sig"]["nm"] == [150.0, 150.0] and rows["sig"]["refs"] == []
    assert [o["nm"] for o in rows["ox"]["options"]] == [[10.0, 10.0], [100.0, 200.0]]
    assert "option A, with NO₂" in rows["ox"]["label"] and "option B" in rows["ox"]["label"] and rows["ox"]["label"].endswith("(S13)")
    # every layer prints its thickness, and the name and the thickness do not run into each other
    for b in S2["blocks"]:
        assert b["thick"] == rows[b["id"]]["label"]
    assert bp.layer_text_clashes(S2) == []
    assert any("Ti/Au 20/130 nm (S16, example)" in line for c in S2["callouts"] for line in c["text"])
    # the drawing is not to scale, by a factor computed from the drawn height
    cap_h = next(b["h"] for b in S2["blocks"] if b["id"] == "cap")
    assert rows["cap"]["drawn_larger"] == bp.drawn_larger(cap_h, [50.0, 100.0]) == "3 × 10⁵ to 6 × 10⁵"
    assert bp.drawn_larger(10, [1e5, 1e5]) == "1 × 10²" and bp.drawn_larger(9.6, [1e6, 1e6]) == "1 × 10¹"


def test_every_nv_lies_inside_the_spin_free_cap():
    c = S2["nv_cap"]
    mean, straggle = coupling.implant_rule_of_thumb(S2["implant_kev"][1])
    assert c["bound_nm"] == pytest.approx(mean + 3 * straggle) and c["cap_min_nm"] == 50.0
    assert c["inside"] and c["margin_nm"] == pytest.approx(50.0 - mean - 3 * straggle) and c["margin_nm"] > 0
    assert c["text"] == {"bound_nm": f"{c['bound_nm']:g}", "margin_nm": f"{c['margin_nm']:g}", "cap_min_nm": "50", "energy_kev": "10"}
    note = S2["dims"][0]["note"]
    assert f"{c['bound_nm']:g} nm" in note and "three straggles" in note and "[teraji2015]" in note
    for text in (note, bp.document(), (ROOT / "web" / "blueprint.html").read_text(encoding="utf-8")):
        assert "spin-free" not in text and "every NV" not in text and "deepest NV" not in text
    doc = bp.document()
    assert "| Layer | Thickness | Traveler step | Source | Drawn larger by |" in doc and "no source in the traveler" in doc
    assert "| ground, left (QDL-08) |" in doc and "| ground, right (QDL-08) |" in doc


def test_thickness_parsing_fails_loudly_on_a_changed_traveler(monkeypatch):
    monkeypatch.setitem(bp._THICK, "cap", ("S03", "Thickness", r"(\d+) to (\d+) mm"))
    with pytest.raises(ValueError, match="S03 Thickness"):
        bp.thicknesses()
