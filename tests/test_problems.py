"""PINN point sets for the rod and the partly heated plate (Ritika, 20 Dec 2026)."""
import importlib.util

import numpy as np
import pytest

from src.physics.config import load_blade_spec, load_config
from src.physics.derived import ramp
from src.pinn.problems import Blade3D, PlatePartial2D, Rod1D, Sizes

SIZES = Sizes(pde=1000, boundary=200)


@pytest.fixture(scope="module")
def config():
    return load_config()


@pytest.fixture(params=["rod", "plate"])
def problem(request, config):
    return Rod1D(config, SIZES) if request.param == "rod" else PlatePartial2D(config, SIZES)


def inside(points, problem):
    return np.all(points >= np.array(problem.lower) - 1e-12) and np.all(points <= np.array(problem.upper) + 1e-12)


def test_bounds_follow_the_config(config):
    g, d = config["geometry"], config["simulation"]["duration"]
    assert Rod1D(config).upper == [g["length"], d]
    assert PlatePartial2D(config).upper == [g["length"], g["width"], d]


def test_shapes_and_every_point_inside(problem):
    batch = problem.batch(np.random.default_rng(0))
    d = problem.spatial_dims + 1
    assert batch["pde"].shape == (1000, d) and inside(batch["pde"], problem)
    X, target = batch["dirichlet"]
    assert X.shape[1] == d and len(target) == len(X) and inside(X, problem)
    if "neumann" in batch:
        Xn, normals = batch["neumann"]
        assert normals.shape == (len(Xn), problem.spatial_dims) and inside(Xn, problem)


def test_same_seed_same_points_other_seed_other_points(problem):
    a = problem.batch(np.random.default_rng(7))
    b = problem.batch(np.random.default_rng(7))
    c = problem.batch(np.random.default_rng(8))
    assert np.array_equal(a["pde"], b["pde"]) and not np.array_equal(a["pde"], c["pde"])


def test_dirichlet_targets(problem):
    X, target = problem.batch(np.random.default_rng(1))["dirichlet"]
    hot = X[:, 0] == 0.0
    assert hot.any() and (~hot).any()
    np.testing.assert_allclose(target[hot], ramp(X[hot, -1], problem.ramp_s))     # theta = ramp on the hot edge
    assert np.all(target[~hot] == 0.0)                                              # 300 K at x = L
    assert np.allclose(X[~hot, 0], problem.upper[0])


def test_plate_hot_points_stay_in_the_heated_band(config):
    plate = PlatePartial2D(config, SIZES)
    X, _ = plate.batch(np.random.default_rng(2))["dirichlet"]
    p = config["boundaries"]["plate_partial"]
    y = X[X[:, 0] == 0.0, 1]
    assert y.min() >= p["heated_y_min_m"] and y.max() <= p["heated_y_max_m"]


def test_plate_insulated_points_and_outward_normals(config):
    plate = PlatePartial2D(config, SIZES)
    X, n = plate.batch(np.random.default_rng(3))["neumann"]
    p, W = config["boundaries"]["plate_partial"], config["geometry"]["width"]
    assert np.allclose(np.linalg.norm(n, axis=1), 1.0)
    left = X[:, 0] == 0.0
    assert np.all((X[left, 1] < p["heated_y_min_m"]) | (X[left, 1] > p["heated_y_max_m"]))  # unheated part only
    assert np.allclose(n[left], [-1.0, 0.0])
    bottom, top = (~left) & (X[:, 1] == 0.0), (~left) & (X[:, 1] == W)
    assert bottom.sum() + top.sum() == (~left).sum()
    assert np.allclose(n[bottom], [0.0, -1.0]) and np.allclose(n[top], [0.0, 1.0])


def test_points_are_packed_towards_the_heated_edge_and_early_times(problem):
    pde = problem.batch(np.random.default_rng(4))["pde"]
    band = min(problem.upper[0], 4 * problem.length_scale)
    uniform_share = band / problem.upper[0]
    assert (pde[:, 0] <= band).mean() > uniform_share + 0.3
    assert (pde[:, -1] <= 2 * problem.ramp_s).mean() > 0.5        # half the times go into the first 2 s


def test_blade_thickness_comes_from_the_profile_code(config):
    blade = Blade3D(config, load_blade_spec(), SIZES)       # used to fail: KeyError 'max_thickness_ratio'
    # 0.501, not 0.5: the closed-trailing-edge NACA curve is slightly thicker than 12 %, so a bound of exactly
    # half the nominal thickness left some surface points outside the domain (Babur's Day 8 fix)
    assert blade.upper[1] == pytest.approx(0.501 * 0.12 * 0.0424)
    assert blade.hot_x == pytest.approx(0.1 * 0.0424)


@pytest.mark.skipif(importlib.util.find_spec("src.geometry.sampling") is None,
                    reason="Shankar's blade sampler (src/geometry/sampling.py) is not on this branch yet")
def test_blade_batch(config):
    blade = Blade3D(config, load_blade_spec(), SIZES)
    batch = blade.batch(np.random.default_rng(5))
    assert batch["pde"].shape == (1000, 4) and inside(batch["pde"], blade)
    assert np.allclose(np.linalg.norm(batch["neumann"][1], axis=1), 1.0)
