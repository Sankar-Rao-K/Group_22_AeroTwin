"""NACA profile and blade spec (Ritika, 13 Dec 2026)."""
import copy

import numpy as np
import pytest

from src.geometry import naca
from src.physics.config import ConfigError, load_blade_spec, validate_blade_spec


def test_parse_code():
    assert naca.parse_code("NACA 0012") == 0.12
    assert naca.parse_code("0020") == 0.20
    for bad in ("2412", "12", "NACA 00AB"):
        with pytest.raises(ValueError):
            naca.parse_code(bad)


def test_max_thickness_is_12_percent_near_30_percent_chord():
    xs = np.linspace(0, 1, 4001)
    yt = naca.half_thickness(xs, 1.0, 0.12)
    assert 2 * yt.max() == pytest.approx(0.12, rel=0.005)
    assert xs[np.argmax(yt)] == pytest.approx(0.30, abs=0.01)


def test_edges_close():
    assert naca.half_thickness(0.0, 1.0, 0.12) == 0.0
    assert naca.half_thickness(1.0, 1.0, 0.12) == pytest.approx(0.0, abs=1e-12)


def test_outline_closed_unique_counter_clockwise():
    out = naca.naca4_profile("0012", 0.0424, 81)
    assert out.shape == (160, 2) and len(np.unique(out, axis=0)) == 160
    assert out[0, 0] == pytest.approx(0.0424) and out[0, 1] == pytest.approx(0.0)    # starts at the trailing edge
    area = 0.5 * np.sum(out[:, 0] * np.roll(out[:, 1], -1) - np.roll(out[:, 0], -1) * out[:, 1])
    assert area > 0                                                                  # counter-clockwise
    assert area == pytest.approx(0.685 * 0.12 * 0.0424**2, rel=0.01)                 # NACA 00xx area ~ 0.685 t c^2


def test_symmetric():
    out = naca.naca4_profile("0012", 1.0, 81)
    upper = out[:81]
    lower = out[81:]
    assert np.allclose(np.sort(upper[1:-1, 0]), np.sort(lower[:, 0]))
    assert np.allclose(np.sort(np.abs(upper[1:-1, 1])), np.sort(np.abs(lower[:, 1])))


def test_inside_profile():
    assert naca.inside_profile(0.3, 0.0, 1.0, 0.12)
    assert not naca.inside_profile(0.3, 0.07, 1.0, 0.12)
    assert not naca.inside_profile(1.2, 0.0, 1.0, 0.12)


def test_blade_spec_loads_with_source():
    spec = load_blade_spec()
    assert spec["chord"] == 0.0424 and spec["span"] == 0.0628
    assert "CR-165608" in spec["source"]


@pytest.mark.parametrize("key,value", [("chord", 0), ("span", -1), ("profile", "NACA 2412"), ("source", "")])
def test_bad_blade_spec_rejected(key, value):
    bad = copy.deepcopy(load_blade_spec())
    bad[key] = value
    with pytest.raises(ConfigError):
        validate_blade_spec(bad)
