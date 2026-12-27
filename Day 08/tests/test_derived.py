"""Tests for the derived quantities (Ritika, 12 Dec 2026)."""
import math

import numpy as np
import pytest

from src.physics import derived
from src.physics.config import load_config


@pytest.fixture()
def config():
    return load_config()


def test_alpha_from_sourced_values(config):
    a = derived.alpha(config)
    assert a == pytest.approx(11.4 / (8190 * 435))
    assert a == pytest.approx(3.20e-6, rel=1e-3)


def test_lengths_and_times(config):
    s = derived.summary(config)
    assert s["diffusion_length_mm"] == pytest.approx(5.66, abs=0.01)
    assert s["heated_depth_1pct_mm"] == pytest.approx(20.6, abs=0.1)
    assert s["fourier_number_rod"] == pytest.approx(0.0032, abs=1e-5)
    assert s["fourier_number_plate_width"] == pytest.approx(0.0128, abs=1e-5)
    assert s["time_to_cross_rod_s"] == pytest.approx(3125, rel=1e-3)


def test_heated_depth_definition():
    a, t = 3.2e-6, 10.0
    from scipy.special import erfc
    x = derived.heated_depth(a, t, 0.01)
    assert erfc(x / (2 * math.sqrt(a * t))) == pytest.approx(0.01, rel=1e-9)
    with pytest.raises(ValueError):
        derived.heated_depth(a, t, 1.5)


def test_ramp_and_hot_edge(config):
    assert np.allclose(derived.ramp([0, 0.25, 1, 7], 1.0), [0, 0.25, 1, 1])
    assert derived.hot_temperature(config, 0.5) == pytest.approx(550)
    assert derived.hot_temperature(config, 3.0) == pytest.approx(800)


def test_new_values_change_alpha_by_about_a_third():
    provisional = 20.0 / (8200 * 500)
    sourced = 11.4 / (8190 * 435)
    assert 1 - sourced / provisional == pytest.approx(0.344, abs=0.005)
