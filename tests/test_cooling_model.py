"""Sanity checks for src/cooling_model.py. Run with: python -m pytest"""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cooling_model import BoilingCurve, copper_cp, simulate_cooling, R_GAS  # noqa: E402


@pytest.fixture(scope="module")
def curve():
    return BoilingCurve(D=0.02)


def test_nitrogen_saturation_temperature(curve):
    assert curve.n2.T_sat == pytest.approx(77.35, abs=0.05)


def test_copper_cp_below_dulong_petit():
    T = np.linspace(77, 300, 50)
    cp = copper_cp(T)
    assert np.all(np.diff(cp) > 0)          # grows with temperature
    assert np.all(cp < 3 * R_GAS)           # stays below the classical limit


def test_regimes_are_ordered(curve):
    assert curve.dT_max < curve.dT_min
    assert curve.q_min < curve.q_max


def test_curve_is_continuous_at_regime_boundaries(curve):
    for dT in (curve.dT_max, curve.dT_min):
        lo, hi = curve.q(dT * (1 - 1e-6)), curve.q(dT * (1 + 1e-6))
        assert hi == pytest.approx(lo, rel=1e-3)


def test_radiation_is_small_in_film_boiling(curve):
    assert curve.radiation(220) / curve.film(220) < 0.01


def test_coating_reduces_to_bare_wetted_surface(curve):
    assert curve.q_coated(5.0, R_c=0.0) == pytest.approx(curve.q_wetted(5.0))


def test_cooling_energy_balance(curve):
    """Heat removed through the surface equals the drop in internal energy."""
    n_per_area = 400.0
    t, T = simulate_cooling(curve, n_per_area, T0=297.0, t_end=400, max_step=0.01)
    q = np.array([curve.q(x - curve.n2.T_sat) for x in T])
    heat_out = np.trapezoid(q, t)
    Tg = np.linspace(T[-1], T[0], 4000)
    energy_drop = n_per_area * np.trapezoid(copper_cp(Tg), Tg)
    assert heat_out == pytest.approx(energy_drop, rel=0.01)
