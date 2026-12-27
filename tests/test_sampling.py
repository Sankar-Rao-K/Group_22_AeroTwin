"""Blade training points from src/geometry/sampling.py (Shankar, 20 Dec 2026)."""
import numpy as np
import pytest

from src.geometry import sampling
from src.geometry.naca import half_thickness
from src.physics.config import load_blade_spec

SPEC = load_blade_spec()
C, S, T = SPEC["chord"], SPEC["span"], 0.12


def inside(p, tol=1e-12):
    return (p[:, 0] >= -tol) & (p[:, 0] <= C + tol) & (p[:, 2] >= -tol) & (p[:, 2] <= S + tol) & \
           (np.abs(p[:, 1]) <= half_thickness(p[:, 0], C, T) + tol)


def test_interior_points_are_inside_the_blade():
    p = sampling.blade_interior(SPEC, 2000, np.random.default_rng(0))
    assert p.shape == (2000, 3) and inside(p).all()


def test_leading_edge_focus():
    rng = np.random.default_rng(1)
    plain = sampling.blade_interior(SPEC, 4000, rng)
    focused = sampling.blade_interior(SPEC, 4000, np.random.default_rng(1), le_fraction=0.5)
    assert inside(focused).all()
    near = lambda p: (p[:, 0] < 0.1 * C).mean()
    assert near(focused) > near(plain) + 0.2


def test_side_points_lie_on_the_surface_with_unit_outward_normals():
    p, n = sampling.blade_side_surface(SPEC, 3000, np.random.default_rng(2))
    assert np.allclose(np.abs(p[:, 1]), half_thickness(p[:, 0], C, T), atol=1e-12)
    assert np.allclose(np.linalg.norm(n, axis=1), 1.0) and np.all(n[:, 2] == 0)
    eps = 2e-5                                              # 0.02 mm
    away = (p[:, 0] > 1e-4) & (p[:, 0] < C - 1e-4)          # leave out the sharp ends
    assert not inside(p[away] + eps * n[away]).any()        # a step along n leaves the blade
    assert inside(p[away] - eps * n[away]).all()            # a step against n goes in


def test_hot_strip_points_stay_in_the_strip():
    hot_x = 0.1 * C
    p, _ = sampling.blade_side_surface(SPEC, 1000, np.random.default_rng(3), (0.0, hot_x))
    assert p[:, 0].min() >= 0 and p[:, 0].max() <= hot_x + 1e-12
    rest, _ = sampling.blade_side_surface(SPEC, 1000, np.random.default_rng(3), (hot_x, C))
    assert rest[:, 0].min() >= hot_x - 1e-12


def test_caps_are_at_root_and_tip_with_matching_normals():
    p, n = sampling.blade_caps(SPEC, 1000, np.random.default_rng(4))
    root, tip = p[:, 2] == 0.0, p[:, 2] == S
    assert (root | tip).all() and root.any() and tip.any()
    assert np.all(n[root] == [0, 0, -1]) and np.all(n[tip] == [0, 0, 1])
    assert inside(p).all()


def test_same_seed_same_points():
    a = sampling.blade_side_surface(SPEC, 200, np.random.default_rng(5))[0]
    b = sampling.blade_side_surface(SPEC, 200, np.random.default_rng(5))[0]
    assert np.array_equal(a, b)
