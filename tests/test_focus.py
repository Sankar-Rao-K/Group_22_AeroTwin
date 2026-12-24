"""The optional depth-based packing: rod and plate (Day 11), blade (Day 12) (Ritika, 21-22 Dec 2026)."""
import numpy as np
import pytest

from scripts.audit_collocation import compare, warmed
from src.physics.config import load_config
from src.physics.config import load_blade_spec
from src.pinn.problems import FOCUS, Blade3D, PlatePartial2D, Rod1D, Sizes, max_half_thickness
from src.geometry.naca import half_thickness

SIZES = Sizes(pde=2000, boundary=400)


@pytest.fixture(scope="module")
def config():
    return load_config()


@pytest.fixture(params=[Rod1D, PlatePartial2D], ids=["rod", "plate"])
def make(request):
    return request.param


def test_default_is_still_the_band(config, make):
    # nobody's training changes unless they ask for focus="depth"
    a = make(config, SIZES).batch(np.random.default_rng(3))
    b = make(config, SIZES, focus="band").batch(np.random.default_rng(3))
    assert make(config).focus == "band" and np.array_equal(a["pde"], b["pde"])


def test_unknown_focus_is_refused(config, make):
    with pytest.raises(ValueError, match="focus"):
        make(config, SIZES, focus="edge")
    assert FOCUS == ("band", "depth")


def test_depth_points_inside_and_reproducible(config, make):
    p = make(config, SIZES, focus="depth")
    a, b = p.batch(np.random.default_rng(4)), p.batch(np.random.default_rng(4))
    assert np.array_equal(a["pde"], b["pde"])
    pde = a["pde"]
    assert np.all(pde >= np.array(p.lower)) and np.all(pde <= np.array(p.upper))


def test_packed_half_stays_within_the_depth_of_its_own_time(config, make):
    p = make(config, SIZES, focus="depth")
    pde = p.batch(np.random.default_rng(5))["pde"]
    packed = pde[SIZES.pde // 2:]
    assert np.all(packed[:, 0] <= p.depth(packed[:, -1]) + 1e-15)


def test_plate_packed_points_hug_the_heated_band(config):
    p = PlatePartial2D(config, SIZES, focus="depth")
    packed = p.batch(np.random.default_rng(6))["pde"][SIZES.pde // 2:]
    b = config["boundaries"]["plate_partial"]
    d = p.depth(packed[:, -1])
    assert np.all(packed[:, 1] >= b["heated_y_min_m"] - d - 1e-15)
    assert np.all(packed[:, 1] <= b["heated_y_max_m"] + d + 1e-15)


def test_depth_puts_more_points_where_heat_has_arrived(config, make):
    rng_seed = 2026
    band = make(config, SIZES)
    depth = make(config, SIZES, focus="depth")
    share = lambda p: warmed(p.batch(np.random.default_rng(rng_seed))["pde"], p).mean()
    assert share(depth) > share(band) + 0.2


def test_compare_table(config):
    rows = compare(config, 500, 1)
    assert [(r["case"], r["focus"]) for r in rows] == [("rod", "band"), ("rod", "depth"), ("plate", "band"),
                                                       ("plate", "depth"), ("blade", "band"), ("blade", "depth")]
    assert all(r["inside_domain"] for r in rows)


# --- Day 12: the blade ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def spec():
    return load_blade_spec()


def test_blade_default_unchanged(config, spec):
    a = Blade3D(config, spec, SIZES).batch(np.random.default_rng(9))
    b = Blade3D(config, spec, SIZES, focus="band").batch(np.random.default_rng(9))
    assert np.array_equal(a["pde"], b["pde"])


def test_blade_depth_points_inside_the_blade(config, spec):
    p = Blade3D(config, spec, SIZES, focus="depth")
    pde = p.batch(np.random.default_rng(10))["pde"]
    x, y = pde[:, 0], pde[:, 1]
    assert np.all(pde >= np.array(p.lower)) and np.all(pde <= np.array(p.upper))
    assert np.all(np.abs(y) <= half_thickness(x, p.chord, p.t_ratio) + 1e-15)


def test_blade_packed_half_reaches_only_strip_plus_depth(config, spec):
    p = Blade3D(config, spec, SIZES, focus="depth")
    packed = p.batch(np.random.default_rng(11))["pde"][SIZES.pde // 2:]
    assert np.all(packed[:, 0] <= p.hot_x + p.depth(packed[:, -1]) + 1e-15)


def test_blade_depth_puts_more_points_where_heat_has_arrived(config, spec):
    share = lambda p: warmed(p.batch(np.random.default_rng(2026))["pde"], p).mean()
    # smaller gain than the plate: the old leading-edge packing already sat close to the heated strip
    assert share(Blade3D(config, spec, SIZES, focus="depth")) > share(Blade3D(config, spec, SIZES)) + 0.05


def test_blade_bound_is_the_exact_profile_maximum(spec):
    c, t = spec["chord"], 0.12
    exact = half_thickness(np.linspace(0, c, 200001), c, t).max()
    assert exact > 0.5 * t * c                                  # why 0.5 * t * c was too tight (Babur, Day 8)
    assert exact <= max_half_thickness(c, t) < 0.501 * t * c    # tighter than the 0.501 safety margin
