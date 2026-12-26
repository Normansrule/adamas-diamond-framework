"""adamas.bloch: Bloch equations against the Lindblad master equation, gates as rotations, and |r|^2 + C^2 = 1."""
import json
import math
from pathlib import Path

import numpy as np
import pytest

from adamas import bloch as B

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("seed", range(6))
def test_bloch_equations_match_lindblad(seed):
    rng = np.random.default_rng(seed)
    r0 = rng.normal(size=3); r0 *= rng.uniform(0, 1) / np.linalg.norm(r0)
    t1 = rng.uniform(1, 20); p = dict(rabi_mhz=rng.uniform(0, 4), detuning_mhz=rng.uniform(-2, 2), phase=rng.uniform(-3, 3),
                                      t1_us=t1, t2_us=rng.uniform(0.2, 2 * t1), z_eq=rng.uniform(-1, 1),
                                      pump_per_us=rng.uniform(0, 1) if seed % 2 else 0.0, z_pump=rng.uniform(-1, 1))
    t = rng.uniform(0.1, 5)
    assert np.allclose(B.evolve(r0, t, **p), B.lindblad_evolve(r0, t, **p), atol=1e-10)


def test_pi_pulse_and_free_relaxation():
    assert np.allclose(B.evolve([0, 0, 1], 0.1, rabi_mhz=5.0), [0, 0, -1], atol=1e-12)      # 1 / (2 Omega)
    r = B.evolve([0, 0, -1], 1e7, t1_us=B.T1_ROOM_US, t2_us=B.T2_ROOM_US, z_eq=0.3)
    assert np.allclose(r, [0, 0, 0.3], atol=1e-9)
    with pytest.raises(ValueError):
        B.lindblad_evolve([1, 0, 0], 1.0, t1_us=1.0, t2_us=3.0)


def test_every_gate_is_a_rotation():
    rng = np.random.default_rng(1)
    for g, u in B.GATES.items():
        n, th = B.axis_angle(u)
        v = B.rotation(n, th)
        phase = np.trace(v.conj().T @ u) / 2
        assert abs(abs(phase) - 1) < 1e-12 and np.allclose(u, phase * v), g
        r = rng.normal(size=3); r /= np.linalg.norm(r)
        assert np.isclose(np.linalg.norm(B.apply_gate(r, u)), 1.0)
    assert B.axis_angle(B.GATES["T"])[1] == pytest.approx(math.pi / 4)
    for g in "XYZH":                                     # a pi turn about -n is the same gate: the sign is fixed
        n, _ = B.axis_angle(-B.GATES[g])
        assert next(x for x in n if abs(x) > 1e-9) > 0
        n2, _ = B.axis_angle(1j * B.GATES[g])
        assert np.allclose(n, n2)
    assert np.allclose(B.apply_gate([0, 0, 1], B.GATES["H"]), [1, 0, 0])


def test_entanglement_shrinks_the_arrow_for_random_pure_states():
    rng = np.random.default_rng(2)
    for _ in range(50):
        psi = rng.normal(size=4) + 1j * rng.normal(size=4); psi /= np.linalg.norm(psi)
        c = B.concurrence(psi)
        for q in (0, 1):
            r = B.reduced_bloch(psi, q)
            assert np.dot(r, r) + c * c == pytest.approx(1.0, abs=1e-12)
    bell = B.partly_entangled(math.pi / 4)
    assert np.allclose(B.reduced_bloch(bell), 0) and B.concurrence(bell) == pytest.approx(1.0)


def test_room_temperature_numbers():
    assert 1e-4 < B.thermal_z(300) < 1e-3                      # in the dark the arrow relaxes to (almost) the center
    assert B.thermal_z(4) > B.thermal_z(300)
    assert 0 < B.reset_z() < 1
    assert B.T2_ROOM_US <= 2 * B.T1_ROOM_US


def test_golden_and_document_are_current():
    g = json.loads((ROOT / "web" / "tests" / "bloch_golden.json").read_text(encoding="utf-8"))
    new = B.golden()
    for a, b in zip(g["evolve"], new["evolve"]):
        assert np.allclose(a["r"], b["r"], atol=1e-12)
    assert g["reset_z"] == pytest.approx(new["reset_z"], abs=1e-12)
    assert (ROOT / "docs" / "BLOCH.md").read_text(encoding="utf-8") == B.document()


def test_green_light_pumps_to_the_reset_value_and_projection_noise():
    z = B.reset_z()
    r = B.evolve([0.6, 0.3, -0.7], 40.0, pump_per_us=0.5, z_pump=z, t1_us=B.T1_ROOM_US, t2_us=B.T2_ROOM_US, z_eq=B.thermal_z())
    assert abs(r[0]) < 1e-8 and abs(r[1]) < 1e-8 and r[2] == pytest.approx(z, abs=1e-3)
    assert B.projection_noise(0.5, 100) == pytest.approx(0.05)
    assert B.projection_noise(0.0, 10) == 0.0


def test_composite_pulses():
    assert B.scaling_exponent("plain") == pytest.approx(2, abs=0.01)
    assert B.scaling_exponent("bb1") == pytest.approx(6, abs=0.01)
    for th in (math.pi / 2, math.pi):                       # BB1 with no error is exactly the target turn
        assert B.infidelity("bb1", th) == pytest.approx(0, abs=1e-12)
        assert B.infidelity("bb1", th, 0.1) < B.infidelity("plain", th, 0.1) / 100
    # no gain against detuning: within a factor of two of the plain pulse
    assert 0.5 < B.infidelity("bb1", math.pi, 0, 0.1) / B.infidelity("plain", math.pi, 0, 0.1) < 2
    assert B.bb1_phase(math.pi) == pytest.approx(math.acos(-0.25))
    u = B.pulse_unitary(math.pi, 0.3, 0.0, 0.0)              # an exact pulse is the rotation about its phase axis
    assert B.average_fidelity(u, B.rotation([math.cos(0.3), math.sin(0.3), 0], math.pi)) == pytest.approx(1)


def test_composite_pulses_with_decay():
    """v0.65.0: with no decay the six-state average equals the gate fidelity; decay only adds error and costs BB1 more;
    the break-even error separates the two regimes and falls as T2 grows."""
    import math
    from adamas import bloch as B
    for kind in ("plain", "bb1"):
        for e in (0.0, 0.05, 0.2):
            assert B.decayed_infidelity(kind, math.pi, e) == pytest.approx(B.infidelity(kind, math.pi, e), abs=1e-12)
            assert B.decayed_infidelity(kind, math.pi, e, 10, 50, B.T1_ROOM_US) > B.infidelity(kind, math.pi, e)
    assert B.decayed_infidelity("bb1", math.pi, 0, 10, 50) > 4 * B.decayed_infidelity("plain", math.pi, 0, 10, 50)
    assert B.pulse_length_us("bb1", math.pi, 10) == pytest.approx(5 * B.pulse_length_us("plain", math.pi, 10))
    for rabi, t2 in ((10, B.T2_ROOM_US), (5, 10.0)):
        e = B.bb1_break_even(rabi, t2, B.T1_ROOM_US)
        lo = B.decayed_infidelity("plain", math.pi, e / 2, rabi, t2, B.T1_ROOM_US) < B.decayed_infidelity("bb1", math.pi, e / 2, rabi, t2, B.T1_ROOM_US)
        hi = B.decayed_infidelity("plain", math.pi, e * 2, rabi, t2, B.T1_ROOM_US) > B.decayed_infidelity("bb1", math.pi, e * 2, rabi, t2, B.T1_ROOM_US)
        assert lo and hi
    rows = B.decay_table()
    for case in ("P6", "B1"):
        be = [r["break_even"] for r in rows if r["case"] == case]
        assert be == sorted(be) and 0.003 < be[0] < 0.01      # longest (cited) T2 first: smallest break-even, under 1 %
    with pytest.raises(ValueError):
        B.decayed_infidelity("bb2")
    with pytest.raises(ValueError):
        B.decayed_infidelity("plain", rabi_mhz=0)


def test_break_even_edges_and_drive_speed():
    import math
    from adamas import bloch as B
    assert B.bb1_break_even(10, 0.05) == math.inf                      # T2 shorter than the pulses: BB1 never wins
    assert B.bb1_break_even(40, B.T2_ROOM_US, B.T1_ROOM_US) < B.bb1_break_even(10, B.T2_ROOM_US, B.T1_ROOM_US)
    with pytest.raises(ValueError):
        B.pulse_length_us("bb2", math.pi, 10)


def test_corpse_corrects_detuning_not_amplitude():
    """v0.67.0: CORPSE [cummins2003] has the published angles, removes most of a detuning error, does nothing for an
    amplitude error, and its break-even detuning separates the two regimes."""
    assert [round(math.degrees(t), 1) for t, _ in B.corpse_sequence(math.pi)] == [420.0, 300.0, 60.0]
    assert [round(math.degrees(t), 1) for t, _ in B.corpse_sequence(math.pi / 6)] == [367.6, 345.1, 7.6]   # Table I, 30°
    assert [ph for _, ph in B.corpse_sequence(math.pi)] == [0.0, math.pi, 0.0]
    for f in (0.02, 0.05, 0.1):
        assert B.infidelity("corpse", math.pi, 0, f) < 0.01 * B.infidelity("plain", math.pi, 0, f)
    assert B.infidelity("corpse", math.pi, 0.1) == pytest.approx(B.infidelity("plain", math.pi, 0.1), rel=1e-9)
    assert B.decayed_infidelity("corpse", math.pi, 0, detuning_ratio=0.1) == pytest.approx(B.infidelity("corpse", math.pi, 0, 0.1), abs=1e-12)
    assert B.pulse_length_us("corpse", math.pi, 1.0) == pytest.approx(13 / 6)
    for rabi, t2 in ((10, B.T2_ROOM_US), (5, 10.0)):
        d = B.break_even("corpse", rabi, t2, B.T1_ROOM_US)
        lo = B.decayed_infidelity("plain", math.pi, 0, rabi, t2, B.T1_ROOM_US, d / 2) < B.decayed_infidelity("corpse", math.pi, 0, rabi, t2, B.T1_ROOM_US, d / 2)
        hi = B.decayed_infidelity("plain", math.pi, 0, rabi, t2, B.T1_ROOM_US, d * 2) > B.decayed_infidelity("corpse", math.pi, 0, rabi, t2, B.T1_ROOM_US, d * 2)
        assert lo and hi
    h = B.hyperfine_case(10.0)
    assert h["ratio"] == pytest.approx(0.2147) and h["corpse_decay"] < 0.1 * h["plain_decay"]
    with pytest.raises(ValueError):
        B.break_even("plain", 10, 100)
    with pytest.raises(ValueError):
        B.pulse_sequence("knill", math.pi)
