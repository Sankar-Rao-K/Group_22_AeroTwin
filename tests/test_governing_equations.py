"""Numbers in docs/governing_equations.md (Pavan, 12 Dec 2026).

Uses the same INCONEL 718 values as Ritika's config, so the document and the
tests stay in step. No imports from other branches.
"""
import math

import numpy as np
import pytest
from scipy.special import erfcinv

K, RHO, CP = 11.4, 8190.0, 435.0          # Ritika's sourced values (21 C)
L, W, T_END = 0.1, 0.05, 10.0
ALPHA = K / (RHO * CP)


def test_alpha():
    assert ALPHA == pytest.approx(3.20e-6, rel=1e-3)


def test_fourier_numbers_and_lengths():
    assert ALPHA * T_END / L**2 == pytest.approx(0.0032, abs=1e-5)
    assert ALPHA * T_END / W**2 == pytest.approx(0.0128, abs=1e-5)
    assert math.sqrt(ALPHA * T_END) * 1000 == pytest.approx(5.66, abs=0.01)
    assert 2 * math.sqrt(ALPHA * T_END) * erfcinv(0.01) * 1000 == pytest.approx(20.6, abs=0.1)


def exact(x, t):
    return np.sin(math.pi * x / L) * np.exp(-ALPHA * (math.pi / L) ** 2 * t)


def test_exact_solution_satisfies_the_heat_equation():
    x = np.linspace(0.01, 0.09, 9)
    t, h, k = 5.0, 1e-4, 1e-2
    dTdt = (exact(x, t + k) - exact(x, t - k)) / (2 * k)
    d2Tdx2 = (exact(x + h, t) - 2 * exact(x, t) + exact(x - h, t)) / h**2
    residual = dTdt - ALPHA * d2Tdx2
    # relative to the size of dT/dt; what is left is finite-difference rounding (about 1e-6)
    assert np.max(np.abs(residual)) / np.max(np.abs(dTdt)) < 1e-4


def test_nondimensional_form_removes_alpha():
    # theta(x*, t*) = sin(pi x*) exp(-pi^2 t*) for every alpha: same value as the dimensional formula
    x, t = 0.03, 7.0
    xs, ts = x / L, ALPHA * t / L**2
    assert exact(x, t) == pytest.approx(math.sin(math.pi * xs) * math.exp(-math.pi**2 * ts))


def test_ramp_starts_at_initial_temperature():
    ramp = lambda t: min(t / 1.0, 1.0)
    assert 300 + 500 * ramp(0.0) == 300.0 and 300 + 500 * ramp(5.0) == 800.0
