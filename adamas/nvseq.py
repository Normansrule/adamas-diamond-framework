"""Pulse sequencer for tapeout option A: a Verilog design (circuits/digital/nvseq.v) that times the laser, the
microwave switch and the photon-counting windows of NV (nitrogen-vacancy) pulse sequences, intended for a Tiny Tapeout
digital tile (the tile it needs is not computed). ADAMAS design, labeled proposed; its timing is checked in simulation (Icarus Verilog) against the Python
model here, so "simulated" is the strongest claim.

One clock period is one timing step. At the Tiny Tapeout clock limit [tinytapeoutspecs2026] a step is about 15 ns,
so every pulse length is a whole number of steps. The useful computed result is what that rounding does to a π
pulse, and the design rule that removes it: set the microwave power so that a π pulse lasts an even number of steps.

    python -m adamas.nvseq          writes docs/build/NVSEQ.md
"""
from __future__ import annotations

import json
import math
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from . import bloch, build_program, experiments, nv, tapeout

ROOT = Path(__file__).resolve().parents[1]
RTL = ROOT / "circuits" / "digital" / "nvseq.v"
TB = ROOT / "circuits" / "digital" / "nvseq_tb.v"
DOC = ROOT / "docs" / "build" / "NVSEQ.md"
GOLDEN = ROOT / "web" / "tests" / "nvseq_golden.json"

STEP_NS = tapeout.sequencer_step_ns()
MODES = {0: "Rabi", 1: "Ramsey", 2: "Hahn echo", 3: "Relaxation"}
BITS = ("laser", "mw", "signal", "reference", "sync", "err", "phase")      # uo_out[0..6]
WIDTH = 16                                                         # bits of each length register
FLIP_FLOPS = {"shift register": 83, "parameter latch": 83, "step counter": WIDTH, "segment index": 4, "running": 1,
              "load edge": 1, "registered outputs": 7}

# The B1 pulsed program (adamas.experiments, Pulsed control): a 3 µs laser pulse initializes, a 300 ns window reads out.
INIT_US, WIN_US = 3.0, 0.3
WAIT_US = 1.0          # dark wait after the laser pulse (illustrative)


def steps(us: float) -> int:
    """Whole timing steps closest to a duration in µs."""
    return max(1, round(us * 1e3 / STEP_NS))


def program(mode: int, pi: int, tau: int, corpse: int = 0) -> dict:
    return {"corpse": corpse, "mode": mode, "init": steps(INIT_US), "win": steps(WIN_US), "wait": steps(WAIT_US), "pi": pi, "tau": tau}


def errors(p: dict) -> list[str]:
    """Why a parameter set is refused. All but the last check mirror 'bad' in nvseq.v (its err output); the width check
    is for the host, because the chip only sees the low 16 bits."""
    out = []
    for k in ("init", "win", "wait", "tau"):
        if p[k] == 0:
            out.append(f"{k} is zero")
    if 2 * p["win"] > p["init"]:
        out.append("the two windows do not fit in the laser pulse")
    if p["mode"] in (1, 2) and (p["pi"] == 0 or p["pi"] % 2):
        out.append("π must be an even, nonzero number of steps so that π/2 is whole")
    if p.get("corpse"):
        if p["mode"] != 2:
            out.append("a CORPSE π is only used in the echo")
        elif p["pi"] % 6:
            out.append("a CORPSE π needs π to be a multiple of 6 steps (7T, 5T and T with π = 3T, and π/2 whole)")
        elif 7 * (p["pi"] // 3) >= 2 ** WIDTH:
            out.append(f"the 7T turn of CORPSE does not fit in {WIDTH} bits")
    if any(p[k] >= 2 ** WIDTH for k in ("init", "win", "wait", "pi", "tau")):
        out.append(f"a length does not fit in {WIDTH} bits")
    return out


def segments(p: dict) -> list[tuple[int, int, int, int]]:
    """One shot as (laser, mw, length in steps, phase); phase 1 is the -x turn of a CORPSE π (v0.68.0)."""
    half, tau, pi = p["pi"] // 2, p["tau"], p["pi"]
    t = pi // 3
    echo_pi = [(0, 1, 7 * t, 0), (0, 1, 5 * t, 1), (0, 1, t, 0)] if p.get("corpse") else [(0, 1, pi, 0)]
    seq = [(1, 0, p["init"], 0), (0, 0, p["wait"], 0)]
    seq += {0: [(0, 1, tau, 0)], 1: [(0, 1, half, 0), (0, 0, tau, 0), (0, 1, half, 0)],
            2: [(0, 1, half, 0), (0, 0, tau, 0), *echo_pi, (0, 0, tau, 0), (0, 1, half, 0)], 3: [(0, 0, tau, 0)]}[p["mode"]]
    return seq


def timeline(p: dict, n: int) -> list[tuple[int, str]]:
    """Output changes for n steps, in the testbench's format: (step, uo_out[6:0] as a binary string, bit 6 first).
    The outputs are registered, so the shot starts one step after run (step 0 is all low). Any length of 2**16 or more
    gives err here, a host-side check: the chip itself would see only the low 16 bits."""
    if errors(p):
        return [(0, "0100000")]
    bits, seq = ["0000000"], segments(p)
    while len(bits) < n:
        for laser, mw, length, phase in seq:
            for j in range(length):
                sig = laser and j < p["win"]
                ref = laser and j >= length - p["win"]
                sync = laser and j == 0
                bits.append(f"{phase}0{int(sync)}{int(ref)}{int(sig)}{mw}{laser}")
    out, last = [], None
    for t, b in enumerate(bits[:n]):
        if b != last:
            out.append((t, b)); last = b
    return out


def run_rtl(p: dict, n: int) -> list[tuple[int, str]] | None:
    """Simulate nvseq.v with Icarus Verilog; None when it is not installed."""
    if not (shutil.which("iverilog") and shutil.which("vvp")):
        return None
    with tempfile.TemporaryDirectory() as d:
        exe = Path(d) / "nvseq"
        subprocess.run(["iverilog", "-g2012", "-o", str(exe), str(RTL), str(TB)], check=True, capture_output=True)
        args = [f"+{k}={v}" for k, v in p.items()] + [f"+steps={n}"]
        res = subprocess.run(["vvp", "-n", str(exe), *args], check=True, capture_output=True, text=True).stdout
    return [(int(a), b) for a, b in re.findall(r"^(\d+) ([01]{7})$", res, re.M)]


def pi_rounding(rabi_mhz: float) -> dict:
    """A π pulse at this Rabi frequency, rounded to the nearest even number of steps (so π/2 is whole)."""
    t_pi = 500.0 / rabi_mhz
    exact = t_pi / STEP_NS
    n = max(2, 2 * round(exact / 2))
    eps = n * STEP_NS / t_pi - 1                     # rotation-angle error, relative
    return {"rabi_mhz": rabi_mhz, "t_pi_ns": t_pi, "exact_steps": exact, "steps": n, "error": eps,
            "infidelity": bloch.infidelity("plain", math.pi, eps)}


def matched_rabi(n_steps: int) -> float:
    """Rabi frequency (MHz) at which a π pulse lasts exactly n_steps steps."""
    return 1e3 / (2 * n_steps * STEP_NS)


def results() -> dict:
    p6 = pi_rounding(build_program.P6_RABI_DESIGN_MHZ)
    b1 = pi_rounding(experiments.PULSED_TRUTH["rabi_mhz"])
    tol = build_program.P6_RABI_TOL
    return {"step_ns": STEP_NS, "p6": p6, "b1": b1, "matched": [(n, matched_rabi(n)) for n in (4, 6, 8, 10)],
            "tol": tol, "tol_infidelity": bloch.infidelity("plain", math.pi, tol),
            "max_us": (2 ** WIDTH - 1) * STEP_NS / 1e3, "flip_flops": sum(FLIP_FLOPS.values()),
            "program": {k: v for k, v in program(2, 4, 40).items() if k in ("init", "win", "wait")},
            "corpse": corpse_rule()}


def corpse_rule() -> dict:
    """A CORPSE π on the sequencer (v0.68.0): π = 3T must be a multiple of 6 steps (T whole, π/2 whole). At the Rabi
    frequency that makes π exactly 6 or 12 steps, the 14N hyperfine case of adamas.bloch (averaged over the three lines)."""
    out = []
    for n in (6, 12):
        f = matched_rabi(n)
        h = bloch.hyperfine_case(f)
        out.append({"pi_steps": n, "rabi_mhz": f, "corpse_steps": 13 * n // 3, "corpse_ns": 13 * n // 3 * STEP_NS,
                    "plain": h["plain_decay"], "corpse": h["corpse_decay"]})
    return out


DEMO = {0: dict(mode=0, init=20, win=4, wait=3, pi=4, tau=6), 1: dict(mode=1, init=20, win=4, wait=3, pi=4, tau=6),
        2: dict(mode=2, init=20, win=4, wait=3, pi=4, tau=4), 3: dict(mode=3, init=20, win=4, wait=3, pi=4, tau=8),
        4: dict(corpse=1, mode=2, init=20, win=4, wait=3, pi=6, tau=4)}


def to_json() -> dict:
    """Data for the Tapeout page: one shot of each mode with short illustrative lengths, and the computed results."""
    demos = {}
    for m, p in DEMO.items():
        n = sum(s[2] for s in segments(p)) + 3
        name = MODES[p["mode"]] + (" with a CORPSE π" if p.get("corpse") else "")
        demos[name] = {"params": p, "segments": segments(p), "changes": timeline(p, n), "steps": n}
    return {"modes": MODES, "bits": BITS, "demos": demos, "results": results(), "flip_flops": FLIP_FLOPS}


def document() -> str:
    r = results(); p6, b1 = r["p6"], r["b1"]; pr = r["program"]
    pct = lambda x: f"{100 * x:+.1f} %"
    L = ["# Option A pulse sequencer (simulated)", "",
         "_Generated from `adamas/nvseq.py` (`adamas build docs`). ADAMAS design, labeled proposed; the timing below is checked "
         "in simulation, not on silicon._", "",
         "`circuits/digital/nvseq.v` is a pulse sequencer with the Tiny Tapeout top-level ports [tinytapeouthdl2026]. It drives "
         "the gate outputs that the rest of option A needs: the laser gate, the microwave switch gate for the off-chip "
         "synthesizer, two counting windows (signal and reference) for the front end, and since v0.68.0 a CORPSE phase output. It runs one of four programs "
         "(Rabi, Ramsey, Hahn echo, relaxation) over and over, and refuses parameters it cannot time.", "",
         "## Timing", "",
         f"At the clock limit of about {tapeout.TT['clock_mhz_max']} MHz [tinytapeoutspecs2026] one step is {STEP_NS:.2f} ns. "
         f"The B1 program (3 µs laser pulse, 300 ns window) becomes {pr['init']} and {pr['win']} steps; the dark wait, "
         f"{pr['wait']} steps, is illustrative. Each length is a {WIDTH}-bit count, so the longest segment is "
         f"{r['max_us']:.0f} µs. A train of one-step gates is a square wave at half the clock, the pads' rated "
         f"{tapeout.TT['out_mhz_max']} MHz, but its edges come at the full clock rate; the specification page says it is unclear "
         "whether the rating means the toggle rate or a square wave [tinytapeoutspecs2026]. ADAMAS therefore keeps every gate "
         "at two steps or more (π at least four steps), and the shortest gates should be checked on the first chip.", "",
         "| Mode | One shot |", "|---|---|",
         "| Rabi | laser (read and reset), wait, microwave for τ |",
         "| Ramsey | laser, wait, π/2, free evolution τ, π/2 |",
         "| Hahn echo | laser, wait, π/2, τ, π, τ, π/2 |",
         "| Relaxation | laser, wait, dark τ |",
         "| Hahn echo with a CORPSE π (v0.68.0) | laser, wait, π/2, τ, 7T, 5T (phase output high), T, τ, π/2, with π = 3T |", "",
         "The outputs are registered, so no decoding glitch reaches a pad; every output follows the counter by one step. "
         "Parameters load when shift_en falls, even if run rises in the same cycle, and the shot restarts. "
         "The signal window is the first window of each laser pulse (it reads the spin the previous shot prepared); the "
         "reference window is its last (the spin is pumped back to mₛ = 0). A testbench shifts in a parameter set, runs "
         "the sequencer and prints every output change; a test compares those changes, step by step, with the Python "
         "model in `adamas/nvseq.py` for all four modes and the refusal cases.", "",
         "## What whole steps do to a π pulse", "",
         "A pulse can only last a whole number of steps, and Ramsey and echo need π/2 = π/2 steps, so π must be even. "
         "The rounding is a rotation-angle error, and its cost is the gate infidelity of `adamas.bloch`:", "",
         "| Rabi frequency | π pulse | Steps (exact → used) | Angle error | π-pulse infidelity |", "|---|---|---|---|---|",
         f"| {p6['rabi_mhz']:.0f} MHz (P6 driver design, ADAMAS) | {p6['t_pi_ns']:.0f} ns | {p6['exact_steps']:.1f} → {p6['steps']} | {pct(p6['error'])} | {p6['infidelity']:.3f} |",
         f"| {b1['rabi_mhz']:.0f} MHz (B1 simulated kit, illustrative) | {b1['t_pi_ns']:.0f} ns | {b1['exact_steps']:.1f} → {b1['steps']} | {pct(b1['error'])} | {b1['infidelity']:.3f} |", "",
         "**Design rule (computed).** Set the microwave power so that π lasts exactly an even number of steps, four or more: "
         + ", ".join(f"{n} steps at {f:.3f} MHz" for n, f in r["matched"]) + ". Then rounding adds nothing, and what is "
         f"left is the drive calibration; at the P6 tolerance of {100 * r['tol']:.0f} % the infidelity is {r['tol_infidelity']:.4f}. "
         "BB1 (v0.55) needs a turn at 104.5°, which a one-bit phase cannot give, so it is still out of reach.", "",
         "## A CORPSE π in the echo (v0.68.0)", "",
         "CORPSE (compensation for off-resonance with a pulse sequence) [cummins2003] needs only +x and −x, so on the chip one "
         "more output is enough; the 180° flip itself is off chip. With the corpse bit set, the echo's π pulse "
         "becomes 7T, 5T and T with π = 3T, and uo_out[6] is high during the 5T turn, for an off-chip 180° phase flip of the "
         "microwave (not designed or priced here). T and π/2 must both be whole, so π must be a multiple of 6 steps; the chip "
         "refuses anything else, and a 7T that does not fit in 16 bits. A test checks the Verilog against the Python model "
         "for these cases too. With the nitrogen-14 spin unpolarized (adamas.bloch, averaged over the three hyperfine lines, "
         "cited room-temperature T₁ and T₂):", "",
         "| π in steps | Rabi frequency | CORPSE π | Plain π infidelity | CORPSE π infidelity |", "|---|---|---|---|---|",
         *[f"| {c['pi_steps']} | {c['rabi_mhz']:.3f} MHz | {c['corpse_steps']} steps, {c['corpse_ns']:.0f} ns | "
           f"{bloch._sci(c['plain'])} | {bloch._sci(c['corpse'])} |" for c in r["corpse"]], "",
         "The shortest CORPSE π, 6 steps, helps; at 12 steps the outer lines sit "
         f"{abs(nv.A_PAR_14N_MHZ) / r['corpse'][1]['rabi_mhz']:.2f} Rabi frequencies off, "
         "and there CORPSE is already worse than a plain pulse. π must be a multiple of 6 steps, so on this sequencer CORPSE "
         "pays at 6 steps and loses at 12. Simulated.", "",
         "## Size", "",
         f"Synthesis with Yosys [wolf2013] keeps {r['flip_flops']} flip-flops: "
         + ", ".join(f"{k} {v}" for k, v in FLIP_FLOPS.items()) + ". A test checks that count. The total cell count "
         "depends on the Yosys version and the cell library; the sky130A mapping and the tile it needs are not computed "
         "here, because the sky130A library is not in this repository.", "",
         "## What stays open", "",
         "- The transimpedance front end that the windows gate is not designed yet.",
         "- The off-chip phase flip that the phase output drives is not designed or priced.",
         "- The phase output switches on the same clock edge as the 7T-to-5T boundary, so the off-chip switch's settling "
         "time comes out of the 5T turn; nothing budgets it yet.",
         "- No sky130A synthesis, placement or timing; the Tiny Tapeout flow would do that.",
         "- Simulation only: no chip has run these sequences on an NV center.", ""]
    return "\n".join(L)


def write(path: Path = DOC) -> Path:
    path.write_text(document(), encoding="utf-8")
    GOLDEN.write_text(json.dumps(to_json(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return path


if __name__ == "__main__":
    print("wrote", write())
