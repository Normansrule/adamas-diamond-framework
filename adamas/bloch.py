"""Qubits on the Bloch sphere: the theory behind every Bloch-sphere picture in ADAMAS (v0.53.0).

A qubit's state is rho = (I + r . sigma) / 2 with r = (<X>, <Y>, <Z>) in the unit ball [nielsen2010]: pure states sit on the
surface, mixed states inside, and the purity is Tr rho^2 = (1 + |r|^2) / 2. For the nitrogen-vacancy (NV) electron spin the
north pole |0> is m_s = 0 (bright) and the south pole |1> is m_s = -1 (about 30 % dimmer) [doherty2013].

1. Bloch equations [bloch1946] in the frame rotating with the drive (time in microseconds, frequencies in MHz):
       dr/dt = 2 pi W x r - ( x / T2, y / T2, (z - z_eq) / T1 ),   W = (Omega cos phi, Omega sin phi, delta)
   Omega is the Rabi frequency, phi the drive phase, delta the detuning. `evolve` solves them exactly with the matrix
   exponential of the 4 x 4 affine generator; tests check it against the Lindblad master equation [lindblad1976] built
   with adamas.opensys.liouvillian (relaxation both ways at rates (1 +/- z_eq) / (2 T1), pure dephasing for the rest of 1/T2).
2. Gates are rotations: any single-qubit gate is, up to a global phase, R_n(theta) = exp(-i theta n . sigma / 2), a turn of
   the arrow by theta about the axis n [nielsen2010]. `axis_angle` reads n and theta from the 2 x 2 matrix.
   X, Y, Z: pi about x, y, z. H: pi about (x + z) / sqrt 2. S: pi/2 about z. T: pi/4 about z.
3. Entanglement shrinks the arrow: in the pure two-qubit state cos t |00> + sin t |11> each qubit on its own has
   r = (0, 0, cos 2t) and the pair's concurrence is C = |sin 2t| [wootters1998]. For every pure two-qubit state
   |r_A|^2 + C^2 = 1, so a maximally entangled qubit, seen alone, sits at the center: it has no direction of its own.
4. Room-temperature NV numbers (the same as adamas.opensys and adamas.qdl): T1 = 6 ms [jarmola2012]; Hahn-echo
   T2 = 1.8 ms in 12C-enriched diamond [balasubramanian2009]. Thermal equilibrium in the (m_s = 0, -1) pair is
   z_eq = tanh(h D / (2 k T)) with D the zero-field splitting [doherty2013] (adamas.nv): about 2e-4 at 300 K, so in the
   dark the arrow relaxes to the center, not to the north pole. Optical pumping puts it near the top (Device Library QDL-06);
   `reset_z` maps the pumped m_s = 0 population of adamas.photophysics onto the (0, -1) pair, assuming m_s = +1 and -1
   are equally populated.

Every Bloch-sphere animation on the website is computed by the browser twin web/assets/sim/bloch.js, checked against
the golden values `write_golden` writes (web/tests/bloch_golden.json).
"""
from __future__ import annotations

import math

import numpy as np
from scipy.linalg import expm

I2 = np.eye(2, dtype=complex)
SX = np.array([[0, 1], [1, 0]], dtype=complex)
SY = np.array([[0, -1j], [1j, 0]], dtype=complex)
SZ = np.array([[1, 0], [0, -1]], dtype=complex)
PAULI = (SX, SY, SZ)

T1_ROOM_US = 6000.0          # [jarmola2012], as adamas.opensys.cz_gate_fidelity(t1_ms=6.0)
T2_ROOM_US = 1800.0          # [balasubramanian2009], as adamas.qdl.T2_ROOM_MS
PUMP_PER_US = 0.5            # green-light pumping rate in the Qubit Lab: illustrative (v0.54.0)

GATES = {                    # name -> 2 x 2 unitary [nielsen2010]
    "X": SX, "Y": SY, "Z": SZ,
    "H": np.array([[1, 1], [1, -1]], dtype=complex) / math.sqrt(2),
    "S": np.diag([1, 1j]).astype(complex),
    "T": np.diag([1, np.exp(1j * math.pi / 4)]).astype(complex),
}


def bloch_vector(rho: np.ndarray) -> np.ndarray:
    """r = (Tr rho X, Tr rho Y, Tr rho Z)."""
    return np.array([float(np.real(np.trace(rho @ s))) for s in PAULI])


def density_matrix(r) -> np.ndarray:
    """rho = (I + r . sigma) / 2."""
    x, y, z = r
    return 0.5 * (I2 + x * SX + y * SY + z * SZ)


def purity(r) -> float:
    """Tr rho^2 = (1 + |r|^2) / 2: 1 on the surface, 1/2 at the center."""
    return 0.5 * (1.0 + float(np.dot(r, r)))


def p_minus1(r) -> float:
    """Probability of reading m_s = -1 (the south pole): (1 - z) / 2."""
    return 0.5 * (1.0 - float(r[2]))


def _rate(t_us: float) -> float:
    return 0.0 if t_us is None or not math.isfinite(t_us) or t_us <= 0 else 1.0 / t_us


def generator(rabi_mhz=0.0, detuning_mhz=0.0, phase=0.0, t1_us=math.inf, t2_us=math.inf, z_eq=0.0,
              pump_per_us=0.0, z_pump=1.0) -> np.ndarray:
    """4 x 4 matrix A with d/dt (x, y, z, 1) = A (x, y, z, 1): the Bloch equations [bloch1946].
    Green light (v0.54.0) adds a pumping rate pump_per_us that drives z toward z_pump and, because the optical cycle
    destroys the phase, removes x and y at the same rate (a schematic model; the rate is an illustrative input)."""
    w = 2 * math.pi * np.array([rabi_mhz * math.cos(phase), rabi_mhz * math.sin(phase), detuning_mhz])
    g1, g2, gp = _rate(t1_us), _rate(t2_us), max(0.0, pump_per_us)
    a = np.zeros((4, 4))
    a[:3, :3] = [[-g2 - gp, -w[2], w[1]], [w[2], -g2 - gp, -w[0]], [-w[1], w[0], -g1 - gp]]
    a[2, 3] = g1 * z_eq + gp * z_pump
    return a


def evolve(r0, t_us: float, **p) -> np.ndarray:
    """Bloch vector after t_us microseconds of the Bloch equations (exact)."""
    v = expm(generator(**p) * t_us) @ np.array([*r0, 1.0])
    return v[:3]


def trajectory(r0, t_us: float, steps: int = 200, **p) -> np.ndarray:
    """(steps + 1) x 3 points of the exact solution from 0 to t_us."""
    step = expm(generator(**p) * (t_us / steps))
    v, out = np.array([*r0, 1.0]), []
    for _ in range(steps + 1):
        out.append(v[:3].copy()); v = step @ v
    return np.array(out)


def lindblad_evolve(r0, t_us: float, rabi_mhz=0.0, detuning_mhz=0.0, phase=0.0, t1_us=math.inf, t2_us=math.inf, z_eq=0.0,
                    pump_per_us=0.0, z_pump=1.0):
    """The same evolution from the Lindblad master equation [lindblad1976] (adamas.opensys.liouvillian), as a check."""
    from .opensys import liouvillian
    w = 2 * math.pi * np.array([rabi_mhz * math.cos(phase), rabi_mhz * math.sin(phase), detuning_mhz])
    h = 0.5 * (w[0] * SX + w[1] * SY + w[2] * SZ)
    g1, g2 = _rate(t1_us), _rate(t2_us)
    gphi = g2 - g1 / 2
    if gphi < -1e-15:
        raise ValueError("T2 cannot exceed 2 T1")
    c = []
    if g1:
        c += [math.sqrt(g1 * (1 + z_eq) / 2) * np.array([[0, 1], [0, 0]], dtype=complex),     # |1> -> |0>, toward +z
              math.sqrt(g1 * (1 - z_eq) / 2) * np.array([[0, 0], [1, 0]], dtype=complex)]     # |0> -> |1>
    if gphi > 0:
        c.append(math.sqrt(gphi / 2) * SZ)
    if pump_per_us > 0:                       # pumping both ways toward z_pump, plus dephasing so x, y also decay at the pump rate
        gp = pump_per_us
        c += [math.sqrt(gp * (1 + z_pump) / 2) * np.array([[0, 1], [0, 0]], dtype=complex),
              math.sqrt(gp * (1 - z_pump) / 2) * np.array([[0, 0], [1, 0]], dtype=complex), math.sqrt(gp / 4) * SZ]
    rho = density_matrix(r0)
    v = expm(liouvillian(h, c) * t_us) @ rho.reshape(-1, order="F")
    return bloch_vector(v.reshape(2, 2, order="F"))


def projection_noise(p: float, shots: int) -> float:
    """Standard deviation of the measured fraction of m_s = -1 outcomes in `shots` ideal projective measurements:
    sqrt(p (1 - p) / shots), quantum projection noise [itano1993]."""
    return math.sqrt(max(0.0, p * (1 - p)) / shots)


def rotation(axis, angle: float) -> np.ndarray:
    """R_n(theta) = exp(-i theta n . sigma / 2)."""
    n = np.asarray(axis, dtype=float); n = n / np.linalg.norm(n)
    return math.cos(angle / 2) * I2 - 1j * math.sin(angle / 2) * (n[0] * SX + n[1] * SY + n[2] * SZ)


def axis_angle(u: np.ndarray) -> tuple[np.ndarray, float]:
    """Axis n and angle theta in [0, pi] with u = e^(i alpha) R_n(theta) [nielsen2010]."""
    v = u / np.sqrt(np.linalg.det(u))
    c = float(np.real(np.trace(v))) / 2
    if c < 0:
        v, c = -v, -c
    theta = 2 * math.acos(min(1.0, c))
    s = math.sin(theta / 2)
    if s < 1e-12:
        return np.array([0.0, 0.0, 1.0]), 0.0
    n = np.array([float(np.real(1j * np.trace(v @ p))) / (2 * s) for p in PAULI])
    n = n / np.linalg.norm(n)
    if abs(theta - math.pi) < 1e-9:          # a turn by pi about n equals one about -n: fix the sign (first nonzero > 0)
        k = next(i for i in range(3) if abs(n[i]) > 1e-9)
        if n[k] < 0:
            n = -n
    return np.round(n, 15) + 0.0, theta


def apply_gate(r, u: np.ndarray) -> np.ndarray:
    """Bloch vector of u rho u^dagger."""
    rho = density_matrix(r)
    return bloch_vector(u @ rho @ u.conj().T)


def reduced_bloch(psi: np.ndarray, qubit: int = 0) -> np.ndarray:
    """Bloch vector of one qubit of a two-qubit pure state (amplitudes in the order 00, 01, 10, 11)."""
    m = np.asarray(psi, dtype=complex).reshape(2, 2)
    rho = m @ m.conj().T if qubit == 0 else m.T @ m.conj()
    return bloch_vector(rho)


def concurrence(psi: np.ndarray) -> float:
    """Concurrence of a pure two-qubit state, |<psi| Y x Y |psi*>| [wootters1998]."""
    psi = np.asarray(psi, dtype=complex)
    return float(abs(psi.conj() @ np.kron(SY, SY) @ psi.conj()))


def partly_entangled(theta: float) -> np.ndarray:
    """cos theta |00> + sin theta |11>."""
    return np.array([math.cos(theta), 0, 0, math.sin(theta)], dtype=complex)


def thermal_z(t_k: float = 300.0) -> float:
    """Equilibrium z of the (m_s = 0, -1) pair at zero field: tanh(h D / (2 k T)), D from adamas.nv."""
    from .constants import H, KB
    from .nv import zero_field_splitting_mhz
    return math.tanh(H * zero_field_splitting_mhz(t_k) * 1e6 / (2 * KB * t_k))


def reset_z() -> float:
    """z after optical pumping, in the (0, -1) pair: (p0 - p_-1) / (p0 + p_-1) with p_+1 = p_-1 = (1 - p0) / 2,
    p0 from adamas.photophysics.polarization (simulated)."""
    from .photophysics import polarization
    p0 = float(polarization())
    pm = (1 - p0) / 2
    return (p0 - pm) / (p0 + pm)


# ---- v0.55.0: real pulses and composite pulses ----
def pulse_unitary(theta: float, phase: float = 0.0, amp_error: float = 0.0, detuning_ratio: float = 0.0) -> np.ndarray:
    """A pulse meant to turn the arrow by theta about (cos phase, sin phase, 0), with the drive amplitude off by a fraction
    amp_error and the drive detuned by detuning_ratio = delta / Omega. Its length is the nominal theta / (2 pi Omega), so the
    real turn is theta sqrt((1 + e)^2 + f^2) about ((1 + e) cos phase, (1 + e) sin phase, f) (the Bloch equations, no decay)."""
    e, f = amp_error, detuning_ratio
    axis = np.array([(1 + e) * math.cos(phase), (1 + e) * math.sin(phase), f])
    return rotation(axis, theta * float(np.linalg.norm(axis)))


def bb1_phase(theta: float) -> float:
    """phi1 = arccos(-theta / (4 pi)) of the BB1 composite pulse [wimperis1994]."""
    return math.acos(-theta / (4 * math.pi))


def bb1_sequence(theta: float, phase: float = 0.0) -> list[tuple[float, float]]:
    """BB1 [wimperis1994]: theta_phase, then pi at phase + phi1, 2 pi at phase + 3 phi1, pi at phase + phi1, as (angle, phase)."""
    p1 = bb1_phase(theta)
    return [(theta, phase), (math.pi, phase + p1), (2 * math.pi, phase + 3 * p1), (math.pi, phase + p1)]


def corpse_sequence(theta: float, phase: float = 0.0) -> list[tuple[float, float]]:
    """CORPSE (compensation for off-resonance with a pulse sequence) [cummins2003]: turns 2 pi + theta/2 - a about +x,
    2 pi - 2a about -x and theta/2 - a about +x, with a = arcsin(sin(theta/2) / 2); it removes the detuning error to
    first and second order in delta / Omega (the n1 = n2 = 1, n3 = 0 member of the family in [cummins2003])."""
    a = math.asin(math.sin(theta / 2) / 2)
    return [(2 * math.pi + theta / 2 - a, phase), (2 * math.pi - 2 * a, phase + math.pi), (theta / 2 - a, phase)]


KINDS = ("plain", "bb1", "corpse")


def pulse_sequence(kind: str, theta: float, phase: float = 0.0) -> list[tuple[float, float]]:
    if kind not in KINDS:
        raise ValueError(f"unknown pulse kind {kind!r}")
    return {"plain": lambda: [(theta, phase)], "bb1": lambda: bb1_sequence(theta, phase), "corpse": lambda: corpse_sequence(theta, phase)}[kind]()


def sequence_unitary(seq, amp_error: float = 0.0, detuning_ratio: float = 0.0) -> np.ndarray:
    u = I2.copy()
    for th, ph in seq:
        u = pulse_unitary(th, ph, amp_error, detuning_ratio) @ u
    return u


def average_fidelity(u: np.ndarray, v: np.ndarray) -> float:
    """Average gate fidelity of u against the target v for one qubit, (|Tr v^dagger u|^2 + 2) / 6 [nielsen2002]."""
    return (abs(np.trace(v.conj().T @ u)) ** 2 + 2) / 6


def infidelity(kind: str, theta: float = math.pi, amp_error: float = 0.0, detuning_ratio: float = 0.0) -> float:
    """1 - F of a plain pulse ('plain'), a BB1 ('bb1') or a CORPSE ('corpse') composite pulse against the ideal turn by theta about x."""
    target = rotation([1, 0, 0], theta)
    seq = pulse_sequence(kind, theta)
    return 1 - average_fidelity(sequence_unitary(seq, amp_error, detuning_ratio), target)


def scaling_exponent(kind: str, theta: float = math.pi, e1: float = 1e-2, e2: float = 2e-2) -> float:
    """Log-log slope of the infidelity against a small amplitude error: 2 for a plain pulse, 6 for BB1 (both are tested)."""
    return math.log(infidelity(kind, theta, e2) / infidelity(kind, theta, e1)) / math.log(e2 / e1)



# ---- v0.65.0: composite pulses with decay during the pulses ----
CARDINAL = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))


def decayed_infidelity(kind: str, theta: float = math.pi, amp_error: float = 0.0, rabi_mhz: float = 10.0,
                       t2_us: float = math.inf, t1_us: float = math.inf, detuning_ratio: float = 0.0) -> float:
    """1 - F of a plain, BB1 or CORPSE pulse (detuning delta = detuning_ratio x Omega, v0.67.0) when the spin also relaxes during the pulses: each turn runs for its nominal length
    angle / (2 pi Omega) under the Bloch equations with drive (1 + e) Omega, T1 and T2 (relaxing toward the center, z_eq = 0).
    F is the state fidelity (1 + r . r_target) / 2 averaged over the six states on the axes; for a unitary that average equals the
    average gate fidelity of average_fidelity (the six states form a 2-design), which a test checks."""
    if rabi_mhz <= 0:
        raise ValueError("the Rabi frequency must be positive")
    seq = pulse_sequence(kind, theta)
    m = np.eye(4)
    for th, ph in seq:
        m = expm(generator(rabi_mhz * (1 + amp_error), detuning_ratio * rabi_mhz, ph, t1_us, t2_us) * (th / (2 * math.pi * rabi_mhz))) @ m
    target = rotation([1, 0, 0], theta)
    f = [(1 + float(np.dot((m @ np.array([*r, 1.0]))[:3], apply_gate(r, target)))) / 2 for r in CARDINAL]
    return 1 - sum(f) / len(f)


def pulse_length_us(kind: str, theta: float, rabi_mhz: float) -> float:
    """Nominal drive time in microseconds of a plain, BB1 or CORPSE pulse turning by theta at Rabi frequency rabi_mhz."""
    if rabi_mhz <= 0:
        raise ValueError("the Rabi frequency must be positive")
    return sum(th for th, _ in pulse_sequence(kind, theta)) / (2 * math.pi * rabi_mhz)


def bb1_break_even(rabi_mhz: float, t2_us: float, t1_us: float = math.inf, theta: float = math.pi) -> float:
    """Amplitude error above which BB1 beats a plain pulse once decay during the pulses is counted (bisection on a
    log scale). Below it the plain pulse is better: its calibration error costs less than BB1's extra time. See break_even."""
    return break_even("bb1", rabi_mhz, t2_us, t1_us, theta)


def break_even(kind: str, rabi_mhz: float, t2_us: float, t1_us: float = math.inf, theta: float = math.pi) -> float:
    """The error a composite pulse corrects (amplitude error for BB1, detuning ratio delta / Omega for CORPSE) above which
    it beats a plain pulse with decay during the pulses (bisection on a log scale). Assumes one crossing between 1e-6 and
    0.5 (checked for the table's cases); returns 0.0 if the composite pulse already wins at 1e-6 and inf if it never wins
    below 0.5."""
    if kind not in ("bb1", "corpse"):
        raise ValueError(f"no break-even for {kind!r}")
    err = (lambda e: {"amp_error": e}) if kind == "bb1" else (lambda e: {"detuning_ratio": e})
    gap = lambda e: (decayed_infidelity("plain", theta, rabi_mhz=rabi_mhz, t2_us=t2_us, t1_us=t1_us, **err(e))
                     - decayed_infidelity(kind, theta, rabi_mhz=rabi_mhz, t2_us=t2_us, t1_us=t1_us, **err(e)))
    lo, hi = 1e-6, 0.5
    if gap(lo) > 0:
        return 0.0
    if gap(hi) < 0:
        return math.inf
    for _ in range(80):
        mid = math.sqrt(lo * hi)
        lo, hi = (mid, hi) if gap(mid) < 0 else (lo, mid)
    return math.sqrt(lo * hi)


def hyperfine_case(rabi_mhz: float) -> dict:
    """A pi pulse centered on the middle 14N hyperfine line sees the two outer lines detuned by +|A_par| and -|A_par|
    (adamas.nv, [felton2009]). With the nitrogen spin unpolarized the three lines are equally likely, so the infidelity is
    the average over detunings 0, +|A_par| and -|A_par| (BB1 depends on the sign of the detuning; plain and CORPSE do not),
    without decay and with the cited room T1 and T2."""
    from . import nv
    f = abs(nv.A_PAR_14N_MHZ) / rabi_mhz
    avg = lambda g: sum(g(d) for d in (0.0, f, -f)) / 3
    return {"rabi_mhz": rabi_mhz, "a_mhz": abs(nv.A_PAR_14N_MHZ), "ratio": f,
            **{k: avg(lambda d, k=k: infidelity(k, math.pi, 0.0, d)) for k in KINDS},
            **{k + "_decay": avg(lambda d, k=k: decayed_infidelity(k, math.pi, 0.0, rabi_mhz, T2_ROOM_US, T1_ROOM_US, d)) for k in KINDS}}


DECAY_T2_US = (T2_ROOM_US, 100.0, 10.0, 1.0)     # the first is cited [balasubramanian2009]; the shorter ones are illustrative


def decay_table() -> list[dict]:
    """Break-even errors (amplitude for BB1, detuning for CORPSE) and the decay-only cost of each pulse, at the two Rabi frequencies of the sequencer
    (the P6 driver design and the B1 simulated truth, as in adamas.nvseq) and the T2 values above, with the cited room T1."""
    from . import build_program, experiments
    rows = []
    for name, rabi in (("P6", build_program.P6_RABI_DESIGN_MHZ), ("B1", experiments.PULSED_TRUTH["rabi_mhz"])):
        for t2 in DECAY_T2_US:
            rows.append({"case": name, "rabi_mhz": rabi, "t2_us": t2, "cited_t2": t2 == T2_ROOM_US,
                         "plain_ns": 1e3 * pulse_length_us("plain", math.pi, rabi), "bb1_ns": 1e3 * pulse_length_us("bb1", math.pi, rabi),
                         "plain_decay": decayed_infidelity("plain", math.pi, 0.0, rabi, t2, T1_ROOM_US),
                         "bb1_decay": decayed_infidelity("bb1", math.pi, 0.0, rabi, t2, T1_ROOM_US),
                         "break_even": bb1_break_even(rabi, t2, T1_ROOM_US),
                         "corpse_decay": decayed_infidelity("corpse", math.pi, 0.0, rabi, t2, T1_ROOM_US),
                         "corpse_break_even": break_even("corpse", rabi, t2, T1_ROOM_US)})
    return rows


def _khz(x: float) -> str:
    return f"{x:.0f} kHz" if x < 1000 else f"{x / 1000:.2f} MHz"


_SUP = {2: "²", 4: "⁴", 6: "⁶"}


def _sci(x: float) -> str:
    """x as 'm × 10⁻ⁿ' with one decimal in the mantissa."""
    m, e = f"{x:.1e}".split("e")
    return f"{m} × 10{str(int(e)).translate(str.maketrans('-0123456789', '⁻⁰¹²³⁴⁵⁶⁷⁸⁹'))}"


def composite_figure(out="docs/img"):
    """Figure 66: a plain pi pulse against the BB1 composite pulse [wimperis1994] when the drive amplitude is off (simulated)."""
    from pathlib import Path
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    fig = plt.figure(figsize=(14, 5.8))
    ax = fig.add_subplot(1, 2, 1)
    es = np.logspace(-3, np.log10(0.3), 120)
    ax.loglog(es, [infidelity("plain", math.pi, e) for e in es], color="#d1495b", lw=2.4, label=f"plain π pulse: 1 − F ∝ ε{_SUP[round(scaling_exponent('plain'))]}")
    ax.loglog(es, [max(infidelity("bb1", math.pi, e), 1e-18) for e in es], color="#00798c", lw=2.4, label=f"BB1 composite π [wimperis1994]: ∝ ε{_SUP[round(scaling_exponent('bb1'))]}")
    ax.loglog(es, [infidelity("bb1", math.pi, 0.0, e) for e in es], color="#00798c", lw=1.4, ls="--", label="BB1 against a detuning δ/Ω instead: no gain")
    ax.loglog(es, [infidelity("plain", math.pi, 0.0, e) for e in es], color="#d1495b", lw=1.4, ls="--", label="plain π against a detuning δ/Ω")
    ax.set_xlabel("Drive amplitude error ε (fraction); dashed: detuning δ/Ω"); ax.set_ylabel("Gate infidelity 1 − F [nielsen2002]")
    ax.set_ylim(1e-14, 1); ax.legend(fontsize=8.5, loc="lower right"); ax.set_title("A composite pulse cancels amplitude errors, not detuning", fontsize=10.5)
    ax = fig.add_subplot(1, 2, 2, projection="3d")
    u, v = np.linspace(0, 2 * np.pi, 40), np.linspace(0, np.pi, 20)
    ax.plot_wireframe(np.outer(np.cos(u), np.sin(v)), np.outer(np.sin(u), np.sin(v)), np.outer(np.ones_like(u), np.cos(v)), color="#b8c4cc", lw=0.4, alpha=0.5)
    e = 0.2
    for kind, col, lw, zo in (("bb1", "#00798c", 1.4, 2), ("plain", "#d1495b", 3.0, 3)):
        seq = [(math.pi, 0.0)] if kind == "plain" else bb1_sequence(math.pi)
        r, pts = np.array([0.0, 0.0, 1.0]), []
        for th, ph in seq:
            for k in range(1, 41):
                pts.append(apply_gate(r, pulse_unitary(th * k / 40, ph, e)))
            r = pts[-1]
        pts = np.array(pts)
        ax.plot(*pts.T, color=col, lw=lw, zorder=zo, label=f"{'plain π' if kind == 'plain' else 'BB1 π'}: ends at z = {r[2]:.3f}")
    ax.text(0, 0, 1.25, "|0⟩", ha="center"); ax.text(0, 0, -1.35, "|1⟩ (target)", ha="center")
    ax.set_xlim(-1, 1); ax.set_ylim(-1, 1); ax.set_zlim(-1, 1); ax.set_box_aspect((1, 1, 1)); ax.set_axis_off(); ax.view_init(elev=18, azim=-60)
    ax.set_title(f"Both with the drive {e:.0%} too strong (illustrative)", fontsize=10.5)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.08), fontsize=9, frameon=False)
    fig.suptitle("Real pulses on the Bloch sphere: plain versus composite (simulated: exact rotations, no decay)", fontsize=12)
    fig.tight_layout()
    p = out / "fig66_composite.png"; fig.savefig(p, dpi=150); plt.close(fig)
    return p


def figure(out="docs/img"):
    """Figure 65: the qubit on the Bloch sphere. (a) relaxation with the room-temperature T1 and T2 of an NV spin;
    (b) gates as rotations; (c) entanglement shrinks each qubit's own arrow (simulated: exact formulas)."""
    from pathlib import Path
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    fig = plt.figure(figsize=(15, 6.4))

    def sphere(ax, title):
        u, v = np.linspace(0, 2 * np.pi, 40), np.linspace(0, np.pi, 20)
        ax.plot_wireframe(np.outer(np.cos(u), np.sin(v)), np.outer(np.sin(u), np.sin(v)), np.outer(np.ones_like(u), np.cos(v)),
                          color="#b8c4cc", lw=0.4, alpha=0.5)
        for d, lab in (((1.25, 0, 0), "x"), ((0, 1.25, 0), "y")):
            ax.plot([0, d[0]], [0, d[1]], [0, d[2]], color="#888888", lw=0.8); ax.text(*d, lab, color="#555555")
        ax.plot([0, 0], [0, 0], [-1.2, 1.2], color="#888888", lw=0.8)
        ax.text(0, 0, 1.3, "|0⟩  mₛ = 0", ha="center"); ax.text(0, 0, -1.45, "|1⟩  mₛ = −1", ha="center")
        ax.set_xlim(-1, 1); ax.set_ylim(-1, 1); ax.set_zlim(-1, 1); ax.set_box_aspect((1, 1, 1)); ax.set_axis_off()
        ax.view_init(elev=18, azim=-60); ax.set_title(title, fontsize=10.5)

    zq = thermal_z()
    ax = fig.add_subplot(1, 3, 1, projection="3d")
    sphere(ax, "(a) Relaxation, NV at room temperature\necho T₂ = 1.8 ms shrinks x, y; T₁ = 6 ms moves z to ≈ 0")
    tr = trajectory([1, 0, 0], 3 * T2_ROOM_US, 600, detuning_mhz=0.001, t1_us=T1_ROOM_US, t2_us=T2_ROOM_US, z_eq=zq)
    ax.plot(*tr.T, color="#00798c", lw=1.4, label="from +x: spirals in (echo-limited T₂; free precession decays faster, T₂*)")
    tr2 = trajectory([0, 0, -1], 3 * T1_ROOM_US, 200, t1_us=T1_ROOM_US, t2_us=T2_ROOM_US, z_eq=zq)
    ax.plot(*tr2.T, color="#d1495b", lw=2.2, label="from |1⟩: climbs to the center (T₁)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.02), fontsize=8.5, frameon=False)

    ax = fig.add_subplot(1, 3, 2, projection="3d")
    sphere(ax, "(b) Gates are rotations\n|0⟩ → H → S → T → X")
    r, cols = np.array([0.0, 0.0, 1.0]), {"H": "#00798c", "S": "#edae49", "T": "#9d7bff", "X": "#d1495b"}
    for g in ("H", "S", "T", "X"):
        n, th = axis_angle(GATES[g])
        pts = np.array([apply_gate(r, rotation(n, th * k / 40)) for k in range(41)])
        ax.plot(*pts.T, color=cols[g], lw=2.2, label=f"{g}: {_PI.get(round(th / math.pi, 6), f'{th:.3f} rad')} about ({n[0]:.2f}, {n[1]:.2f}, {n[2]:.2f})")
        r = pts[-1]
    ax.quiver(0, 0, 0, *r, color="#222222", lw=1.6, arrow_length_ratio=0.12)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.02), fontsize=8.5, frameon=False)

    ax = fig.add_subplot(1, 3, 3)
    th = np.linspace(0, math.pi / 2, 181)
    ax.plot(th / math.pi, [np.linalg.norm(reduced_bloch(partly_entangled(t))) for t in th], color="#00798c", lw=2.4,
            label="length of one qubit's own arrow |r|")
    ax.plot(th / math.pi, [concurrence(partly_entangled(t)) for t in th], color="#d1495b", lw=2.4, label="concurrence C [wootters1998]")
    ax.plot(th / math.pi, [purity(reduced_bloch(partly_entangled(t))) for t in th], color="#888888", lw=1.6, ls="--",
            label="purity of one qubit (1 + |r|²)/2")
    ax.set_xlabel("θ / π in  cos θ |00⟩ + sin θ |11⟩"); ax.set_ylim(0, 1.05)
    ax.set_title("(c) Entanglement shrinks each qubit's arrow:\n|r|² + C² = 1 for pure pairs", fontsize=10.5)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), fontsize=8.5, frameon=False)
    fig.suptitle("The qubit on the Bloch sphere (simulated: exact solutions; detuning 1 kHz in (a) is illustrative)", fontsize=12)
    fig.tight_layout()
    p = out / "fig65_bloch.png"; fig.savefig(p, dpi=150); plt.close(fig)
    return p


_PI = {1.0: "π", 0.5: "π/2", 0.25: "π/4"}


def golden() -> dict:
    """Values the browser twin (web/assets/sim/bloch.js) must reproduce."""
    cases = [
        ([0, 0, 1], 0.1, dict(rabi_mhz=5.0)),
        ([0, 0, 1], 0.37, dict(rabi_mhz=3.0, detuning_mhz=1.5, phase=0.7)),
        ([1, 0, 0], 2.0, dict(detuning_mhz=0.4, t1_us=50.0, t2_us=8.0, z_eq=0.2)),
        ([0.3, -0.5, 0.6], 1.3, dict(rabi_mhz=2.0, detuning_mhz=-0.8, phase=-1.1, t1_us=7.0, t2_us=3.0, z_eq=-0.4)),
        ([0, 0, -1], 9000.0, dict(t1_us=T1_ROOM_US, t2_us=T2_ROOM_US, z_eq=thermal_z())),
        ([0.4, 0.5, -0.6], 2.5, dict(rabi_mhz=1.5, detuning_mhz=0.2, t1_us=30.0, t2_us=6.0, pump_per_us=0.5, z_pump=0.8)),
    ]
    evo = [{"r0": list(map(float, r0)), "t": t, "p": p, "r": evolve(r0, t, **p).tolist()} for r0, t, p in cases]
    gates = {}
    for g, u in GATES.items():
        n, th = axis_angle(u)
        gates[g] = {"axis": n.tolist(), "angle": th,
                    "images": [apply_gate(r, u).tolist() for r in ([0, 0, 1], [1, 0, 0], [0, 1, 0], [0.2, -0.3, 0.5])]}
    ent = [[t, reduced_bloch(partly_entangled(t)).tolist(), concurrence(partly_entangled(t))] for t in (0, 0.2, math.pi / 8, 0.6, math.pi / 4, 1.3)]
    noise = [[p, n, projection_noise(p, n)] for p, n in ((0.5, 100), (0.1, 1000), (0.93, 37))]
    comp = []
    for th in (math.pi / 2, math.pi):
        for e, f in ((0.0, 0.0), (0.1, 0.0), (-0.2, 0.05)):
            comp.append({"theta": th, "e": e, "f": f, "bb1_phase": bb1_phase(th),
                         "plain": apply_gate([0, 0, 1], pulse_unitary(th, 0.0, e, f)).tolist(),
                         "bb1": apply_gate([0, 0, 1], sequence_unitary(bb1_sequence(th), e, f)).tolist()})
    return {"evolve": evo, "gates": gates, "entangled": ent, "noise": noise, "composite": comp, "pump_per_us": PUMP_PER_US, "thermal_z": thermal_z(), "reset_z": reset_z(),
            "t1_us": T1_ROOM_US, "t2_us": T2_ROOM_US}


def to_json() -> dict:
    """What the website's Bloch scenes need from Python."""
    return {"t1_us": T1_ROOM_US, "t2_us": T2_ROOM_US, "thermal_z": thermal_z(), "reset_z": reset_z()}


def write_golden(path: str = "web/tests/bloch_golden.json") -> str:
    import json
    from pathlib import Path
    p = Path(path); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(golden(), indent=1) + "\n", encoding="utf-8")
    return str(p)


def document() -> str:
    """docs/BLOCH.md: the qubit on the Bloch sphere, with every number computed here."""
    zq, rz = thermal_z(), reset_z()
    gl = []
    for g, u in GATES.items():
        n, th = axis_angle(u)
        gl.append(f"| {g} | {_PI.get(round(th / math.pi, 6), f'{th:.3f} rad')} | ({n[0]:.3f}, {n[1]:.3f}, {n[2]:.3f}) |")
    el = []
    for t in (0, math.pi / 12, math.pi / 8, math.pi / 6, math.pi / 4):
        r, c = reduced_bloch(partly_entangled(t)), concurrence(partly_entangled(t))
        el.append(f"| {t / math.pi:.4f} π | {np.linalg.norm(r):.3f} | {c:.3f} | {purity(r):.3f} |")
    end = evolve([1, 0, 0], 3 * T2_ROOM_US, detuning_mhz=0.001, t1_us=T1_ROOM_US, t2_us=T2_ROOM_US, z_eq=zq)
    dr = decay_table()
    cp_deg = ", ".join(f"{math.degrees(t):.0f}°" for t, _ in corpse_sequence(math.pi))
    cp_len = pulse_length_us("corpse", math.pi, 1.0) / pulse_length_us("plain", math.pi, 1.0)
    cl = [f"| {r['rabi_mhz']:g} MHz ({r['case']}) | {r['t2_us']:g} µs{' [balasubramanian2009]' if r['cited_t2'] else ' (illustrative)'} | "
          f"{_sci(r['corpse_decay'])} | " + ("never below 0.5 | — |" if math.isinf(r['corpse_break_even']) else
          f"{r['corpse_break_even']:.3f} | {_khz(1e3 * r['corpse_break_even'] * r['rabi_mhz'])} |") for r in dr]
    hf = [hyperfine_case(r) for r in sorted({r["rabi_mhz"] for r in dr}, reverse=True)]
    hl = [f"| {h['rabi_mhz']:g} MHz | {h['ratio']:.3f} | {_sci(h['plain_decay'])} | {_sci(h['bb1_decay'])} | {_sci(h['corpse_decay'])} |" for h in hf]
    dl = [f"| {r['rabi_mhz']:g} MHz ({r['case']}) | {r['t2_us']:g} µs{' [balasubramanian2009]' if r['cited_t2'] else ' (illustrative)'} | "
          f"{_sci(r['plain_decay'])} | {_sci(r['bb1_decay'])} | {100 * r['break_even']:.1f} % |" for r in dr]
    return f"""# The qubit on the Bloch sphere

*Generated by `adamas.bloch` (`python -m adamas.cli build docs`); do not edit by hand. Figure 65: [docs/img/fig65_bloch.png](img/fig65_bloch.png); Figure 66: [docs/img/fig66_composite.png](img/fig66_composite.png).*

Every Bloch-sphere picture in ADAMAS (the [Qubit Lab](https://normansrule.github.io/adamas-diamond-framework/labs/qubit.html),
the Device Library, the Fab Journey and the Entanglement Lab) is computed from the formulas below. The browser twin
`web/assets/sim/bloch.js` is checked against this module by `web/tests/bloch.test.mjs`. All of it is **simulated**: exact
solutions of textbook equations with the room-temperature times cited below, not measurements.

## The state is an arrow

A qubit's state is ρ = (I + r·σ)/2 with r = (⟨X⟩, ⟨Y⟩, ⟨Z⟩) inside the unit ball [nielsen2010]. Pure states sit on the surface and
mixed states inside; the purity is Tr ρ² = (1 + |r|²)/2. For the nitrogen-vacancy (NV) electron spin, the north pole |0⟩ is
mₛ = 0, which fluoresces brighter, and the south pole |1⟩ is mₛ = −1, about 30 % dimmer [doherty2013] [gruber1997].
A measurement does not read the arrow: it returns mₛ = −1 with probability (1 − z)/2.

## Motion: the Bloch equations

In the frame rotating with the microwave drive [bloch1946]:

    dr/dt = 2π W × r − ( x/T₂, y/T₂, (z − z_eq)/T₁ ),   W = (Ω cos φ, Ω sin φ, δ)

Ω is the Rabi frequency, φ the drive phase and δ the detuning. A pulse turns the arrow about W (Rabi [rabi1937]); free time
turns it about z at δ (Ramsey [ramsey1950]); a π pulse in the middle of the free time undoes a static spread of δ (echo
[hahn1950]). `adamas.bloch.evolve` solves the equations exactly and the tests check it against the Lindblad master equation
[lindblad1976] of `adamas.opensys`.

Room-temperature NV numbers used everywhere in ADAMAS: T₁ = {T1_ROOM_US / 1000:g} ms [jarmola2012] and Hahn-echo
T₂ = {T2_ROOM_US / 1000:g} ms in carbon-12-enriched diamond [balasubramanian2009]. The thermal equilibrium of the
(mₛ = 0, −1) pair is z_eq = tanh(hD / 2kT) = {zq:.1e} at 300 K (D from `adamas.nv`), so **in the dark the arrow relaxes to the
center, not to the top**: started on the equator, it has length {np.linalg.norm(end):.3f} after 3 T₂ (Figure 65a). That decay uses
the Hahn-echo T₂, as if each spin's static detuning were refocused; an arrow precessing freely decays faster, with T₂*. Green light
pumps it up: the simulated optical pumping of `adamas.photophysics` gives z = {rz:.2f} in the (0, −1) pair, taking mₛ = ±1 as
equally populated.

## Light and shots in the Qubit Lab (v0.54.0)

With T₁ or T₂ set, every spin of the Qubit Lab's ensemble follows these equations exactly, each with its own static
detuning. The echo then shows what it can and cannot do: it undoes the static spread (T₂*) but still decays as e^(−τ/T₂).
Green light adds a pumping rate γ_p that drives z toward the optical-reset value above and removes x and y at the same rate,
because the optical cycle destroys the phase. This is a schematic model with an illustrative γ_p = {PUMP_PER_US:g} per µs, checked
against the Lindblad equation with pumping both ways plus dephasing. A shot is an ideal projective measurement: the fraction
of mₛ = −1 outcomes in n shots scatters by √(p(1 − p)/n), the quantum projection noise [itano1993]; for p = 0.5 and
100 shots that is {projection_noise(0.5, 100):.2f}. Real room-temperature readout adds photon shot noise on top (Device
Library QDL-05).

## Real pulses and composite pulses (v0.55.0)

A real pulse is a turn with errors. If the drive amplitude is off by a fraction ε (for example across an ensemble, or a
badly calibrated line), the arrow turns by (1 + ε)θ; if the drive is detuned by δ, the turning axis tilts toward z, to (Ω, 0, δ).
The average gate fidelity of a one-qubit operation U against its target V is F = (|Tr V†U|² + 2)/6 [nielsen2002].
A plain π pulse loses 1 − F = {infidelity("plain", math.pi, 0.1):.4f} at ε = 0.1, growing as ε{_SUP[round(scaling_exponent("plain"))]}.
The BB1 (broadband composite pulse no. 1 of Wimperis) [wimperis1994] follows the turn θ with π, 2π and π turns at phases φ₁, 3φ₁ and φ₁, where
φ₁ = arccos(−θ/4π) ({math.degrees(bb1_phase(math.pi)):.2f}° for θ = π); the extra turns undo the amplitude error to high order:
1 − F = {_sci(infidelity("bb1", math.pi, 0.1))} at ε = 0.1, growing as ε{_SUP[round(scaling_exponent("bb1"))]}. BB1 does not help against
detuning (at δ/Ω = 0.1: plain {infidelity("plain", math.pi, 0, 0.1):.4f}, BB1 {infidelity("bb1", math.pi, 0, 0.1):.4f}), and for θ = π it takes
five times as long, so it trades decoherence for calibration error. Figure 66; the Qubit Lab has a drive-spread slider and a
BB1 π button, and the Device Library's drive line (QDL-08) shows the comparison on an ensemble. All values are simulated
with exact rotations and no decay; the error sizes are illustrative.

## When the longer pulse stops paying off (v0.65.0)

The comparison above has no decay. With decay, each turn of a π pulse runs for its nominal length under the Bloch
equations with the cited room-temperature T₁ = {T1_ROOM_US / 1000:g} ms [jarmola2012] and a T₂ (`adamas.bloch.decayed_infidelity`; the
fidelity is averaged over the six states on the axes, which equals the gate fidelity above when there is no decay, as a test
checks). A plain π pulse then pays for its calibration error, BB1 for its five-times-longer drive. BB1 is better only above a
break-even amplitude error ε*:

| Rabi frequency | T₂ | Plain π, decay only | BB1 π, decay only | BB1 better above ε* |
|---|---|---|---|---|
{chr(10).join(dl)}

The {dr[0]['rabi_mhz']:g} MHz case is the P6 driver design and the {dr[len(DECAY_T2_US)]['rabi_mhz']:g} MHz case the B1 simulated truth, as in the pulse
sequencer (NVSEQ.md); a π pulse lasts {dr[0]['plain_ns']:.0f} or {dr[len(DECAY_T2_US)]['plain_ns']:.0f} ns, BB1 five times that. With the cited
T₂ of a single NV in carbon-12-enriched diamond, BB1 pays off once the drive is off by more than about
{100 * max(r['break_even'] for r in dr if r['cited_t2']):.1g} %, far below the illustrative 10 % error used above; with T₂ = 1 µs (illustrative)
the plain pulse wins until the error is 20 % or more. A faster drive moves ε* down: BB1's extra decay falls in proportion to
1/Ω while the calibration error it removes does not. Simulated; T₂ values other than the first are illustrative.

## A pulse for detuning: CORPSE (v0.67.0)

BB1 does not correct detuning. CORPSE (compensation for off-resonance with a pulse sequence) [cummins2003] does: for a
turn θ it applies 2π + θ/2 − a about +x, 2π − 2a about −x and θ/2 − a about +x, with a = arcsin(sin(θ/2)/2)
({cp_deg} for θ = π, {cp_len:.2f} times as long as a plain π pulse), and removes the detuning error to first and second order in δ/Ω [cummins2003]. At δ/Ω = 0.1 a
plain π pulse loses {_sci(infidelity("plain", math.pi, 0, 0.1))}, BB1 {_sci(infidelity("bb1", math.pi, 0, 0.1))} and CORPSE
{_sci(infidelity("corpse", math.pi, 0, 0.1))}; against an amplitude error CORPSE is no better than a plain pulse
(both {_sci(infidelity("corpse", math.pi, 0.1))} at ε = 0.1). With decay during the pulses, CORPSE is better only above a
break-even detuning:

| Rabi frequency | T₂ | CORPSE π, decay only | CORPSE better above δ*/Ω | δ* |
|---|---|---|---|---|
{chr(10).join(cl)}

Where this matters on an NV center: with the nitrogen-14 nuclear spin unpolarized, a π pulse aimed at the middle hyperfine
line is off by ±{hf[0]['a_mhz']:.3f} MHz (the hyperfine constant |A∥| [felton2009]) on the other two. Averaged over the three equally likely
lines, with the cited T₁ and T₂:

| Rabi frequency | δ/Ω on the outer lines | Plain π | BB1 π | CORPSE π |
|---|---|---|---|---|
{chr(10).join(hl)}

Simulated with the Bloch equations; T₂ values other than the first in the break-even table are illustrative. Neither
pulse corrects both errors at once; a sequence that does is not modeled.

## Gates are turns

Every single-qubit gate is, up to a global phase, a rotation R_n(θ) = exp(−iθ n·σ/2) of the arrow [nielsen2010]
(`adamas.bloch.axis_angle` reads n and θ from the matrix):

| Gate | Turn θ | Axis n |
|---|---|---|
{chr(10).join(gl)}

## Entanglement shrinks each qubit's arrow

In the pure two-qubit state cos θ |00⟩ + sin θ |11⟩, each qubit seen alone has r = (0, 0, cos 2θ), and the pair's
concurrence is C = |sin 2θ| [wootters1998]. For every pure two-qubit state |r|² + C² = 1 (the tests check random states):

| θ | Length of one qubit's arrow | Concurrence C | Purity of one qubit |
|---|---|---|---|
{chr(10).join(el)}

A Bell pair leaves both arrows at the center. Nothing Alice does to her qubit changes Bob's arrow, whatever its length
[ghirardi1980]; for a Bell pair that arrow is the center, so in the Entanglement Lab Bob sees 50/50 whatever she does.

## Where the scenes appear

| Scene | What it shows | Where |
|---|---|---|
| Rabi | a resonant pulse turns \\|0⟩ to \\|1⟩ | Device Library QDL-08, QDL-27; Fab Journey B1.3 |
| Finding the dip | off resonance the arrow never reaches the bottom (pulsed picture of the dip) | Fab Journey A1.5, B1.2 |
| Ramsey | free precession turns a field into a phase | electron-spin sensing devices (QDL-12, 17, 19, 20, 21, 24); Fab Journey B1.4 |
| Echo | the π pulse refocuses the fan of spins | QDL-18; Fab Journey B1.5 |
| Gates | X, Y, Z, H, S, T as turns, with buttons | QDL-01 |
| Composite pulse | a drive spread fans the spins after a plain π; BB1 closes the fan | QDL-08 |
| Relaxation | T₂ shrinks the arrow on the equator; T₁ brings an arrow from \\|1⟩ to the center | QDL-01 |
| Reset | green light pumps the arrow up | QDL-06; Fab Journey B1.1 |
| Readout | the arrow is projected to a pole | QDL-05 |
| Entanglement | each qubit's own arrow shrinks | coupler and link devices (QDL-03, 04, 10, 11, 13 to 16); Fab Journey S18 (what the measured coupling would enable); Entanglement Lab |

Pulse lengths, Rabi frequencies, detunings and ensemble spreads inside the scenes are illustrative and labeled so; only
T₁, T₂, z_eq and the pumped z come from the cited sources or simulations above. Devices whose qubit is a nuclear spin or an
ensemble with other times (for example the nuclear Ramsey gyroscope, QDL-23) show no scene rather than an electron-spin one. These pictures show one qubit or one pair;
they say nothing about how a diamond processor compares with superconducting qubits.
"""


def write(path: str = "docs/BLOCH.md") -> str:
    from pathlib import Path
    Path(path).write_text(document(), encoding="utf-8")
    write_golden()
    return path
