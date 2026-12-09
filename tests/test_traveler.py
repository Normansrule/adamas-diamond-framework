from pathlib import Path

from adamas import traveler as T

ROOT = Path(__file__).resolve().parents[1]


def test_every_step_is_complete():
    assert len(T.STEPS) == 20 and len({s["id"] for s in T.STEPS}) == 20
    for s in T.STEPS:
        for key in ("why", "equipment", "params", "checks", "safety", "failures", "silicon", "short"):
            assert s[key], (s["id"], key)
        for name, unit, lo, hi, src in s["checks"]:
            assert lo is None or hi is None or lo < hi, (s["id"], name)


def test_thermal_budget_is_respected():
    for v in T.VARIANTS:                                       # every product variant is buildable as written
        assert T.thermal_violations(v) == [], v
    # the full flow at default parameters runs a hot hydrogen plasma after NV creation: the rule must catch it (audit E22)
    assert any("passivate" in x for x in T.thermal_violations())
    assert "S11E" in T.ORDER and "S11E" not in T.VARIANTS["hot_logic"]["skip"]   # E/D logic needs the ENH mask (audit E23)
    assert T.step_index("S07") < T.step_index("S09")          # NV anneal before gold
    assert T.step_index("S12") < T.step_index("S13")          # NO2 is capped immediately by ALD


def test_variants_and_geometry_reference_real_steps():
    for v in T.VARIANTS.values():
        assert set(v["skip"]) <= set(T.ORDER)
    for sh in T.XS:
        assert sh[6] in T.ORDER and (sh[7] is None or sh[7] in T.ORDER)
    # gold exists after S09 and is patterned into source and drain after S11
    k = T.step_index("S11")
    assert {sh[0] for sh in T.XS if T.visible(sh, k)} >= {"AuS", "AuD", "CHdev", "COr", "NV"}


def test_markdown_traveler_is_up_to_date():
    assert (ROOT / "docs" / "process" / "TRAVELER.md").read_text(encoding="utf-8") == T.to_markdown(), "run: make traveler"


def test_variant_checks_follow_the_variant_parameters():
    """A variant may replace a pass window only where its own parameters differ; the qubit cap of S03 is checked against
    the cap thickness stated in S03, not against the 1 to 5 µm of a device layer (v0.58.0)."""
    import re
    from adamas import traveler as tv
    s03 = tv.STEPS[tv.step_index("S03")]
    _, val, src = next(p for p in s03["params"] if p[0] == "Thickness")
    lo_nm, hi_nm = (float(x) for x in re.search(r"(\d+) to (\d+) nm ¹²C cap", val).groups())
    k = [c[0] for c in s03["checks"]].index("Layer thickness")
    assert tv.checks(s03)[k] == s03["checks"][k] == ("Layer thickness", "µm", 1.0, 5.0, "ADAMAS")
    assert tv.checks("S03", "qubit")[k] == ("Layer thickness", "µm", lo_nm / 1000, hi_nm / 1000, src)
    for vid, v in tv.VARIANTS.items():
        for s in tv.STEPS:
            got = tv.checks(s, vid)
            assert [c[0] for c in got] == [c[0] for c in s["checks"]]          # same order, so run logs stay valid
            for name in tv.variant_checks(vid).get(s["id"], {}):
                assert name in [c[0] for c in s["checks"]], (vid, s["id"], name)
        assert tv.to_json()["variants"][vid]["checks"] == tv.variant_checks(vid)
        for sid in tv.variant_checks(vid):
            assert sid not in v["skip"], (vid, sid)                            # no window for a step the variant skips
    md = tv.to_markdown()
    assert "| Layer thickness | 1 to 5 µm; room-temperature qubit register chip variant: 0.05 to 0.1 µm [teraji2015] [balasubramanian2009] | ADAMAS |" in md


def test_qubit_route_and_blueprint_cap_agree_with_the_s03_check():
    from adamas import blueprint, journey, traveler as tv
    crit = next(c for c in next(x for x in journey._l2_steps() if x["id"] == "S03")["criteria"] if c["check"] == "Layer thickness")
    cap = next(t for t in blueprint.thicknesses() if t["id"] == "cap")
    assert [crit["min"] * 1000, crit["max"] * 1000] == cap["nm"]
    assert all(c[2] is None or c[3] is None or c[2] <= c[3] for vid in tv.VARIANTS for s in tv.STEPS for c in tv.checks(s, vid))


def test_variants_run_the_steps_their_device_routes_use():
    """Every step a Device Library route uses is run by the route's variant, and the sensor variant runs exactly the steps
    its routes use, so its checks are not those of a flow no sensor follows (v0.59.0)."""
    from collections import defaultdict
    from adamas import qdl, traveler as tv
    used = defaultdict(set)
    for d in qdl.DEVICES:
        used[d["route"]["variant"]] |= set(d["route"]["steps"])
    for vid, steps in used.items():
        run = {s["id"] for s in tv.STEPS} - set(tv.VARIANTS[vid]["skip"])
        assert steps <= run, (vid, sorted(steps - run))
    assert {s["id"] for s in tv.STEPS} - set(tv.VARIANTS["sensor"]["skip"]) == used["sensor"]
    assert tv.thermal_violations("sensor") == []


def test_a_variant_can_mark_a_check_not_run():
    from adamas import traveler as tv
    s06 = tv.checks("S06", "sensor")
    assert s06[0] == ("Aperture diameter (SEM of test field)", tv.NOT_RUN, None, None, "blanket implant, no apertures")
    assert s06[1] == tv.checks("S06")[1]                                     # the dose is still logged
    assert tv.checks("S06", "qubit") == tv.checks("S06")                      # the qubit chip uses apertures
    for vid in tv.VARIANTS:                                                   # no window is set for a skipped step
        for sid, over in tv.variant_checks(vid).items():
            assert sid not in tv.VARIANTS[vid]["skip"]
            for unit, lo, hi, src in over.values():
                assert unit != tv.NOT_RUN or (lo is None and hi is None and src and not src.startswith("not run"))
    md = tv.to_markdown()
    assert "| Aperture diameter (SEM of test field) | 10 to 60 nm; NV quantum sensor variant: not run (blanket implant, no apertures) | ADAMAS |" in md
    assert "room-temperature qubit register chip variant: 0.05 to 0.1 µm" in md and "NV quantum sensor variant: 0.05" not in md
