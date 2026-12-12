"""Build ideas (adamas.ideas): every part, use, step and machine is real and read from the library; ideas are proposed."""
from pathlib import Path

from adamas import atlas, ideas as I, qdl, traveler

ROOT = Path(__file__).resolve().parent.parent
ALL = I.ideas()


def test_every_idea_is_built_from_real_parts_and_rests_on_a_real_sourced_use():
    assert len(ALL) == 23 and len(I.DOMAINS) == 9 and len(I.STRUCTURES) == 10 and len({i["id"] for i in ALL}) == len(ALL)
    for i in ALL:
        assert i["label"] == "proposed"
        assert i["domain"] in I.DOMAINS and i["structure"] in I.STRUCTURES
        assert i["parts"] and all(p in qdl.BY_ID for p in i["parts"])
        a = i["anchor"]
        assert a["device"] in i["parts"]                                   # the use belongs to one of the parts
        uc = next(u for u in qdl.BY_ID[a["device"]]["use_cases"] if u["name"] == a["use"])
        assert a["label"] == uc["label"] and a["refs"] == uc["refs"] and a["refs"]
        for p in i["parts_status"]:
            assert p["status"] == qdl.BY_ID[p["device"]]["status"]["label"]
        assert i["weakest"] == max((p["status"] for p in i["parts_status"]), key=I.ORDER.index)
        assert i["cryogenic"] == any(p["status"] == "cryogenic" for p in i["parts_status"])
        steps = [s for s in i["route"] if not s.startswith("X")]
        assert all(s in traveler.ORDER for s in steps) and steps == sorted(steps, key=traveler.ORDER.index)
        for x in i["extras"]:                                              # extension steps keep their own label and sources
            src = next(e for p in i["parts"] for e in qdl.BY_ID[p]["route"].get("extra", []) if e["id"] == x["id"])
            assert (x["label"], x["refs"]) == (src["label"], src["refs"]) and x["id"] in i["route"]
            if x["after"] in i["route"]:
                assert i["route"].index(x["id"]) > i["route"].index(x["after"])
        assert all(m in atlas.ATLAS for m in i["atlas"])
        assert not any(c.isdigit() for c in i["what"] + i["first_test"] + i["caveat"])  # the idea's own text holds no numbers


def test_every_domain_and_used_structure_has_ideas_and_every_device_family_is_reached():
    assert all(any(i["domain"] == d for i in ALL) for d in I.DOMAINS)
    used = {p for i in ALL for p in i["parts"]}
    assert {qdl.BY_ID[p]["family"] for p in used} == {d["family"] for d in qdl.DEVICES}


def test_a_build_that_adds_nv_steps_to_a_transistor_flow_reports_the_broken_rule():
    b02 = next(i for i in ALL if i["id"] == "B02")
    assert b02["flow"] == "power" and b02["flow_gaps"] == ["S06", "S07", "S18"]
    assert b02["flow_conflicts"] == traveler.thermal_violations("power", run={"S06", "S07", "S18"})
    assert any("S08" in c and "passivate" in c for c in b02["flow_conflicts"])
    assert traveler.thermal_violations("power") == []                     # the plain power flow is fine
    assert set(b02["flow_gaps"]) <= set(b02["route"]) and "S08" in b02["route"] and b02["extras"] == []
    for i in ALL:
        if not i["flow"]:
            assert i["flow_gaps"] == [] and i["flow_conflicts"] == []
    assert [i["id"] for i in ALL if i["flow"]] == ["B02"]


def test_structures_follow_their_defining_steps():
    by = {i["id"]: i for i in ALL}
    assert "X20a" in by["B04"]["route"] and by["B04"]["structure"] == "nano"     # nanodiamond mill
    assert "X17a" in by["B13"]["route"] and by["B13"]["structure"] == "tip"      # tip etch
    assert "X25a" in by["B11"]["route"]                                          # maser cavity
    assert "X07a" in by["B21"]["route"] and by["B21"]["structure"] == "diode" and by["B21"]["flow"] is None
    assert "QDL-17" not in by["B06"]["parts"] and by["B02"]["caveat"] and by["B11"]["caveat"]


def test_document_and_golden_are_current_and_honest():
    import json
    assert (ROOT / "docs" / "IDEAS.md").read_text(encoding="utf-8") == I.document()
    assert json.loads(I.GOLDEN.read_text(encoding="utf-8")) == json.loads(json.dumps(I.to_json()))
    page = (ROOT / "web" / "ideas.html").read_text(encoding="utf-8")
    for text in (I.document(), page):
        assert "proposed" in text and "superconducting" not in text.replace("No idea implies parity with superconducting", "")
