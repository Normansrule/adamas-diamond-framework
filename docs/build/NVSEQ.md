# Option A pulse sequencer (simulated)

_Generated from `adamas/nvseq.py` (`adamas build docs`). ADAMAS design, labeled proposed; the timing below is checked in simulation, not on silicon._

`circuits/digital/nvseq.v` is a pulse sequencer with the Tiny Tapeout top-level ports [tinytapeouthdl2026]. It drives three digital outputs that the rest of option A needs: the laser gate, the microwave switch gate for the off-chip synthesizer, and two counting windows (signal and reference) for the front end. It runs one of four programs (Rabi, Ramsey, Hahn echo, relaxation) over and over, and refuses parameters it cannot time.

## Timing

At the clock limit of about 66 MHz [tinytapeoutspecs2026] one step is 15.15 ns. The B1 program (3 µs laser pulse, 300 ns window) becomes 198 and 20 steps; the dark wait, 66 steps, is illustrative. Each length is a 16-bit count, so the longest segment is 993 µs. A train of one-step gates is a square wave at half the clock, the pads' rated 33 MHz, but its edges come at the full clock rate; the specification page says it is unclear whether the rating means the toggle rate or a square wave [tinytapeoutspecs2026]. ADAMAS therefore keeps every gate at two steps or more (π at least four steps), and the shortest gates should be checked on the first chip.

| Mode | One shot |
|---|---|
| Rabi | laser (read and reset), wait, microwave for τ |
| Ramsey | laser, wait, π/2, free evolution τ, π/2 |
| Hahn echo | laser, wait, π/2, τ, π, τ, π/2 |
| Relaxation | laser, wait, dark τ |

The outputs are registered, so no decoding glitch reaches a pad; every output follows the counter by one step. Parameters load when shift_en falls, even if run rises in the same cycle, and the shot restarts. The signal window is the first window of each laser pulse (it reads the spin the previous shot prepared); the reference window is its last (the spin is pumped back to mₛ = 0). A testbench shifts in a parameter set, runs the sequencer and prints every output change; a test compares those changes, step by step, with the Python model in `adamas/nvseq.py` for all four modes and the refusal cases.

## What whole steps do to a π pulse

A pulse can only last a whole number of steps, and Ramsey and echo need π/2 = π/2 steps, so π must be even. The rounding is a rotation-angle error, and its cost is the gate infidelity of `adamas.bloch`:

| Rabi frequency | π pulse | Steps (exact → used) | Angle error | π-pulse infidelity |
|---|---|---|---|---|
| 10 MHz (P6 driver design, ADAMAS) | 50 ns | 3.3 → 4 | +21.2 % | 0.071 |
| 5 MHz (B1 simulated kit, illustrative) | 100 ns | 6.6 → 6 | -9.1 % | 0.014 |

**Design rule (computed).** Set the microwave power so that π lasts exactly an even number of steps, four or more: 4 steps at 8.250 MHz, 6 steps at 5.500 MHz, 8 steps at 4.125 MHz, 10 steps at 3.300 MHz. Then rounding adds nothing, and what is left is the drive calibration; at the P6 tolerance of 5 % the infidelity is 0.0041. The sequencer has one on/off microwave gate and no phase output, so composite pulses such as BB1 (v0.55), which need pulses at set phases, are out of reach for this design until an IQ (in-phase and quadrature) modulator and phase outputs are added.

## Size

Synthesis with Yosys [wolf2013] keeps 192 flip-flops: shift register 82, parameter latch 82, step counter 16, segment index 4, running 1, load edge 1, registered outputs 6. A test checks that count. The total cell count depends on the Yosys version and the cell library; the sky130A mapping and the tile it needs are not computed here, because the sky130A library is not in this repository.

## What stays open

- The transimpedance front end that the windows gate is not designed yet.
- No sky130A synthesis, placement or timing; the Tiny Tapeout flow would do that.
- Simulation only: no chip has run these sequences on an NV center.
