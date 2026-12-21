"""Tapeout track (adamas.tapeout): costs are computed from quoted prices, every claim is labeled and cited, and the
diamond-on-CMOS integration that only works cold stays labeled cryogenic."""
import re
import sys
from pathlib import Path

import pytest

from adamas import atlas, atlas_prices, qdl, tapeout as T

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))


def _keys():
    from refs_common import load
    return {r.key for r in load()}


def test_shuttle_fees_are_computed_from_the_quoted_prices():
    assert T.tt_tiles("2x2") == 4 and T.tt_tiles("1x2") == 2
    assert T.tt_cost_eur("2x2", 2) == 4 * 70 + 2 * 40 == 360
    assert T.tt_cost_eur("1x2", 0) == 140                          # the analog minimum of two tiles
    assert T.tt_cost_eur("1x2", 3) == 140 + 2 * 40 + 100           # pins after the first two cost more
    for bad in (-1, 7):
        with pytest.raises(ValueError):
            T.tt_cost_eur("2x2", bad)
    assert T.xh018_cost_eur(1.5) == (10 * 1080, 10 * 1126)          # billed at the 10 mm² minimum
    assert T.xh018_cost_eur(11.2) == (12 * 1080, 12 * 1126)         # rounded up to the next mm²


def test_prices_match_the_atlas_so_they_live_in_one_place():
    tile, xh = atlas_prices.SOURCED["M29"]
    assert tile[0] == T.TT_PRICE["ref"] and tile[4]["per tile"] == T.TT_PRICE["tile_eur"]
    note = tile[5]
    assert T.TT_PRICE == {"ref": "tinytapeout2026", "tile_eur": 70, "min_tiles_analog": 2, "pin_eur_first2": 40, "pin_eur_after": 100}
    for n in (140, 40, 100):
        assert re.search(rf"(?<!\d){n} EUR", note)
    assert T.XH018["eur_per_mm2"] == (min(xh[4].values()), max(xh[4].values())) and T.XH018["min_mm2"] == atlas_prices.XH018_MIN_MM2


def test_the_demonstrated_stack_needs_the_2x2_size_and_the_drive_stays_off_the_tiny_tapeout_chip():
    p = T.plan()
    assert not p["A"]["fits_1x2"] and p["A"]["smallest_fit_for_kim_stack"] == "2x2" == T.A_SIZE
    assert p["A"]["fee_eur"] == 360 and p["B"]["billed_mm2"] == 10 and p["B"]["fee_eur"] == (10800, 11260)
    assert T.IBRAHIM["mw_ghz"] * 1e3 > T.TT["out_mhz_max"]          # 2.87 GHz cannot pass a 33 MHz pad
    on = {b["id"]: b["on_chip"] for b in T.blocks()}
    assert not on["mwsource"]["A"] and not on["mwdrive"]["A"] and on["mwsource"]["B"]
    assert not on["laser"]["A"] and not on["laser"]["B"]
    assert all(b["off_chip"] for b in T.blocks() if not b["on_chip"]["A"])


def test_every_claim_is_labeled_and_cited_with_a_real_key():
    keys = _keys()
    for n in T.NEEDS:
        assert n["label"] in T.LABELS and n["access"] in T.ACCESS and n["refs"]
        cited = set(re.findall(r"\[([a-z0-9]+)\]", n["silicon"] + n["diamond"]))
        assert cited <= set(n["refs"]) and set(n["refs"]) <= keys
    for o in T.OPTIONS.values():
        assert o["label"] == "proposed" and {o["ref"], o["price_ref"]} <= keys
    for b in T.blocks():
        assert b["label"] in T.LABELS and set(b["refs"]) <= keys
        assert b["label"] == "proposed" or not (b["on_chip"]["A"] or b["on_chip"]["B"])   # on-chip designs are proposals
    for chip in (T.KIM, T.IBRAHIM, T.LI, T.TT, T.TT_PRICE, T.XH018, T.DIAMOND_PLATE):
        assert chip["ref"] in keys
    doc_keys = set(re.findall(r"\[([a-z0-9]+)\]", T.document()))
    assert doc_keys <= keys


def test_cold_integration_is_labeled_cryogenic_and_no_diamond_shuttle_is_claimed():
    t6 = next(n for n in T.NEEDS if n["id"] == "T6")
    cold = next(s for s in t6["diamond"].split(". ") if "[li2024]" in s)
    assert cold.startswith("Cryogenic only") and f"{T.LI['temp_k']} K" in cold
    t2 = next(n for n in T.NEEDS if n["id"] == "T2")
    assert t2["access"] == "planned" and t2["label"] != "demonstrated"
    t3 = next(n for n in T.NEEDS if n["id"] == "T3")
    assert t3["access"] != "shuttle"
    assert "p-bit" in T.document() and "separate project" in T.document()
    assert "ADAMAS proposal" in T.VERDICT and "Lower bound" in T.document()


def test_bill_of_materials_keeps_currencies_apart_and_reads_the_atlas():
    rows = T.bom()
    assert rows[0]["price"] == T.plan()["A"]["fee_eur"] and rows[0]["currency"] == "EUR"
    for mid, row in (("M52", rows[1]), ("M55", rows[2])):
        key, name, cur, _, prices, _ = atlas_prices.SOURCED[mid][0]
        assert (row["source"], row["item"], row["currency"], row["price"]) == (key, name, cur, max(prices.values()))
    assert len({r["currency"] for r in rows}) == 2
    assert "Total" not in T.document() and "nothing is converted" in T.document()


def test_links_point_at_real_library_items():
    from adamas import build_program, traveler
    for n in T.NEEDS:
        for a in n["adamas"]:
            if a.startswith("QDL-"):
                assert a in qdl.BY_ID
            elif re.fullmatch(r"M\d+", a):
                assert a in atlas.ATLAS
            elif re.fullmatch(r"S\d+(–S\d+)?", a):
                assert all(s in traveler.ORDER for s in a.split("–"))
            elif re.fullmatch(r"P\d", a):
                assert a in build_program.DOCS
            else:
                assert a in ("A1", "PDK-0"), a


def test_generated_document_and_web_golden_are_current():
    import json
    assert (ROOT / "docs" / "build" / "TAPEOUT.md").read_text(encoding="utf-8") == T.document()
    assert json.loads(T.GOLDEN.read_text(encoding="utf-8")) == json.loads(json.dumps(T.to_json()))
