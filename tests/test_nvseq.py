"""Option A pulse sequencer (adamas.nvseq, circuits/digital/nvseq.v): the Verilog timing equals the Python model step
for step, bad parameters are refused, and the π-pulse rounding numbers follow from the step length."""
import json
import math
import re
import shutil
import subprocess

import pytest

from adamas import bloch, build_program, experiments, nvseq as N, tapeout

HAVE_IVERILOG = shutil.which("iverilog") is not None


def test_step_and_program_come_from_the_tiny_tapeout_clock_and_the_b1_program():
    assert N.STEP_NS == pytest.approx(1e3 / tapeout.TT["clock_mhz_max"])
    b1 = next(e for e in experiments.EXPERIMENTS if e["id"] == "B1")
    text = json.dumps(b1["steps"], ensure_ascii=False)
    assert "3 µs laser pulse" in text and "300 ns laser readout window" in text
    p = N.program(2, 4, 40)
    assert (p["init"], p["win"]) == (198, 20)                  # 3 µs and 0.3 µs at 15.15 ns per step
    assert N.errors(p) == []


def test_python_model_shot_structure():
    for m, p in N.DEMO.items():
        seg = N.segments(p)
        assert seg[0] == (1, 0, p["init"], 0) and seg[1] == (0, 0, p["wait"], 0)
        mw = sum(s[2] for s in seg if s[1])
        corpse_extra = 13 * (p["pi"] // 3) - p["pi"] if p.get("corpse") else 0      # CORPSE π: 7T + 5T + T instead of 3T
        assert mw == {0: p["tau"], 1: p["pi"], 2: 2 * p["pi"], 3: 0}[p["mode"]] + corpse_extra
        assert sum(s[2] for s in seg if s[3]) == (5 * p["pi"] // 3 if p.get("corpse") else 0)
        ch = dict(N.timeline(p, 3 * sum(s[2] for s in seg)))
        assert ch[0] == "0000000" and ch[1] == "0010101"          # registered: the shot starts one step after run
        assert ch[1 + p["win"]] == "0000001" and ch[1 + p["init"] - p["win"]] == "0001001"


def test_refusals():
    ok = dict(mode=1, init=20, win=4, wait=3, pi=4, tau=6)
    assert N.errors(ok) == []
    for bad in (dict(ok, pi=5), dict(ok, pi=0), dict(ok, tau=0), dict(ok, win=11), dict(ok, wait=0), dict(ok, init=2 ** 16)):
        assert N.errors(bad), bad
        assert N.timeline(bad, 10) == [(0, "0100000")]
    assert N.errors(dict(ok, mode=0, pi=5)) == []               # Rabi does not use π/2
    assert any("16 bits" in e for e in N.errors(dict(ok, win=2 ** 16 + 1)))   # host-side: the chip would see WIN = 1
    echo = dict(ok, mode=2, pi=6, corpse=1)
    assert N.errors(echo) == []
    for bad in (dict(echo, mode=1), dict(echo, pi=4), dict(echo, pi=8), dict(echo, pi=28092)):
        assert N.errors(bad), bad
    assert N.errors(dict(echo, pi=28086)) == []                 # 7T = 65534 still fits in 16 bits


@pytest.mark.skipif(not HAVE_IVERILOG, reason="Icarus Verilog not installed")
def test_rtl_matches_the_python_model_step_for_step():
    cases = list(N.DEMO.values()) + [N.program(2, 4, 40), N.program(1, 6, 25), N.program(0, 4, 7), N.program(3, 4, 100),
                                     dict(mode=1, init=20, win=4, wait=3, pi=5, tau=6), dict(mode=2, init=20, win=11, wait=3, pi=4, tau=6),
                                     dict(mode=2, init=20, win=10, wait=1, pi=2, tau=1),     # windows meet; one-step segments
                                     dict(mode=0, init=2, win=1, wait=1, pi=2, tau=1),
                                     dict(mode=3, init=65535, win=32767, wait=1, pi=4, tau=1),  # 16-bit maximum
                                     dict(corpse=1, mode=2, init=20, win=4, wait=3, pi=12, tau=2),     # CORPSE π: 28, 20, 4
                                     dict(corpse=1, mode=2, init=20, win=4, wait=3, pi=4, tau=2),      # refused: not a multiple of 6
                                     dict(corpse=1, mode=1, init=20, win=4, wait=3, pi=6, tau=2),      # refused: not echo
                                     dict(corpse=1, mode=0, init=20, win=4, wait=3, pi=6, tau=2),      # refused: Rabi
                                     dict(corpse=1, mode=2, init=20, win=4, wait=3, pi=28092, tau=2),  # refused: 7T > 16 bits
                                     dict(corpse=1, mode=2, init=20, win=4, wait=3, pi=28086, tau=2)]  # 7T = 65534 fits
    # The testbench stops shifting and raises run in the same cycle, so every case also checks that the load is not lost.
    for p in cases:
        n = 2 * sum(s[2] for s in N.segments(p)) + 7
        assert N.run_rtl(p, n) == N.timeline(p, n), p


@pytest.mark.skipif(shutil.which("yosys") is None, reason="Yosys not installed")
def test_synthesis_keeps_the_expected_flip_flops(tmp_path):
    log = subprocess.run(["yosys", "-q", "-p", f"read_verilog {N.RTL}; synth -top tt_um_adamas_nvseq; tee -o {tmp_path / 's.txt'} stat"],
                         capture_output=True, text=True, check=True)
    stat = (tmp_path / "s.txt").read_text()
    ffs = sum(int(n) for n in re.findall(r"\$_\w*DFF\w*_\s+(\d+)", stat))
    assert ffs == sum(N.FLIP_FLOPS.values()) == 195, (ffs, log.stderr)


def test_pi_rounding_numbers():
    r = N.results()
    p6 = r["p6"]
    assert p6["rabi_mhz"] == build_program.P6_RABI_DESIGN_MHZ and p6["steps"] % 2 == 0
    assert p6["steps"] == 4 and p6["error"] == pytest.approx(4 * N.STEP_NS / 50 - 1)
    assert p6["infidelity"] == pytest.approx(bloch.infidelity("plain", math.pi, p6["error"]))
    assert r["b1"]["rabi_mhz"] == experiments.PULSED_TRUTH["rabi_mhz"] and r["b1"]["steps"] == 6
    for n, f in r["matched"]:
        assert N.pi_rounding(f)["error"] == pytest.approx(0, abs=1e-12) and N.pi_rounding(f)["steps"] == n
    assert r["tol_infidelity"] < p6["infidelity"]


def _close(a, b):
    """Golden equality with a tolerance on floats: the Bloch infidelities differ in the last digits across NumPy builds."""
    if isinstance(a, dict):
        return isinstance(b, dict) and a.keys() == b.keys() and all(_close(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return isinstance(b, list) and len(a) == len(b) and all(_close(x, y) for x, y in zip(a, b))
    if isinstance(a, float) or isinstance(b, float):
        return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)
    return a == b


def test_document_and_golden_are_current_and_labeled():
    assert N.DOC.read_text(encoding="utf-8") == N.document()
    assert _close(json.loads(N.GOLDEN.read_text(encoding="utf-8")), json.loads(json.dumps(N.to_json())))
    d = N.document()
    assert "labeled proposed" in d and "simulation" in d and "illustrative" in d
    assert "tt_um_adamas_nvseq" in N.RTL.read_text() and all(port in N.RTL.read_text() for port in
                                                              ("ui_in", "uo_out", "uio_in", "uio_out", "uio_oe", "ena", "clk", "rst_n"))
