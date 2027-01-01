"""Team sensor layout for the inverse test (Ritika, 30 Dec 2026)."""
import copy

import numpy as np
import pytest

from scripts.sensor_layout_check import check, node_index
from src.physics.config import load_config
from src.sensors.layout_config import load_layout, sample_times, validate_layout
from src.solver.plate_refinement import aligned_plate_counts


@pytest.fixture(scope="module")
def config():
    return load_config()


@pytest.fixture(scope="module")
def layout():
    return load_layout()


def test_layout_loads_and_fits_the_plate(config, layout):
    sensors = validate_layout(layout, config)
    assert [s[0] for s in sensors] == ["S1", "S2", "S3", "S4", "S5", "S6"]
    assert all(0 < x < 0.1 and 0 < y < 0.05 for _, x, y in sensors)


def test_every_sensor_is_on_a_node_of_the_aligned_grid(config, layout):
    nx, ny = aligned_plate_counts(config)
    x, y = np.linspace(0, 0.1, nx), np.linspace(0, 0.05, ny)
    for _, xs, ys in validate_layout(layout, config):
        node_index(x, xs), node_index(y, ys)          # raises if not on a node
    with pytest.raises(ValueError):
        node_index(x, 0.0025)


@pytest.mark.parametrize("change", [
    lambda L: L["sensors"][0].update(x_mm=0),                  # on the heated edge
    lambda L: L["sensors"][0].update(y_mm=60),                 # outside the plate
    lambda L: L["sensors"][1].update(id="S1"),                 # duplicate id
    lambda L: L.update(noise_std_K=-1),
    lambda L: L.update(sample_interval_s=0),
    lambda L: L.update(plate_case="default"),
])
def test_bad_layouts_are_refused(config, layout, change):
    bad = copy.deepcopy(layout)
    change(bad)
    with pytest.raises(ValueError):
        validate_layout(bad, config)


def test_reading_times(config, layout):
    t = sample_times(layout, config)
    assert len(t) == 20 and t[0] == 0.5 and t[-1] == 10.0
    assert np.allclose(np.diff(t), 0.5)


def test_check_numbers_follow_the_physics(config, layout):
    summary = check(config, layout)[0]
    s = {row["id"]: row for row in summary["sensors"]}
    rise10 = [s[k]["rise_K"]["10s"] for k in ("S1", "S2", "S3", "S4")]
    assert rise10 == sorted(rise10, reverse=True)                         # deeper sensors warm less
    assert s["S6"]["rise_K"]["10s"] < s["S2"]["rise_K"]["10s"]           # outside the band, same depth: cooler
    assert s["S5"]["rise_K"]["10s"] < s["S2"]["rise_K"]["10s"]           # off the band centre: a little cooler
    assert all(row["first_reading_above_noise_s"] is not None for row in summary["sensors"])


def test_faster_heat_warms_every_sensor(config, layout):
    summary = check(config, layout)[0]
    assert all(row["alpha_plus_10pct_change_at_10s_K"] > 0 for row in summary["sensors"])
