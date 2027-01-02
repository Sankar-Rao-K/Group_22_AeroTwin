"""Settings-panel parameter ranges (Ritika, 31 Dec 2026)."""
import copy
import importlib.util

import pytest

from src.physics.conductivity import BTU_IN_PER_FT2_H_F, load_table
from src.physics.config import load_config
from src.physics.ui_parameters import NAMES, in_range, load_ui_parameters, validate_ui_parameters


@pytest.fixture(scope="module")
def ui():
    return load_ui_parameters()


@pytest.fixture(scope="module")
def config():
    return load_config()


def test_file_is_valid_and_complete(ui, config):
    params = validate_ui_parameters(ui, config)
    assert tuple(sorted(params)) == tuple(sorted(NAMES))


def test_conductivity_sourced_range_is_the_table(ui):
    T, k = load_table(column=2)
    lo, hi = ui["parameters"]["thermal_conductivity"]["sourced_range"]
    assert lo == pytest.approx(round(k.min(), 2)) and hi == pytest.approx(round(k.max(), 2))
    assert hi == pytest.approx(199 * BTU_IN_PER_FT2_H_F, abs=0.01)


def test_only_conductivity_claims_a_source(ui):
    sourced = [n for n, p in ui["parameters"].items() if p["sourced_range"] is not None]
    assert sourced == ["thermal_conductivity"]
    assert all("modelling choice" in p["ui_range_basis"] for p in ui["parameters"].values())


@pytest.mark.skipif(importlib.util.find_spec("api.what_if") is None, reason="Babur's api/what_if.py not on this branch yet")
def test_every_slider_stays_inside_the_solver_limits(ui):
    from api.what_if import OVERRIDES
    for name, p in ui["parameters"].items():
        _, _, lo, hi = OVERRIDES[name]
        assert lo <= p["ui_min"] and p["ui_max"] <= hi, name


@pytest.mark.parametrize("change", [
    lambda U: U["parameters"].pop("density"),
    lambda U: U["parameters"]["density"].update(default=9500),
    lambda U: U["parameters"]["duration"].update(ui_min=40),
    lambda U: U["parameters"]["thermal_conductivity"].update(default=12.0, ui_min=5),
    lambda U: U["parameters"]["heating_ramp_seconds"].update(ui_range_basis=""),
    lambda U: U["parameters"]["density"].update(sourced_range=[9000, 8000], sourced_range_basis="x"),
])
def test_bad_files_are_refused(ui, config, change):
    bad = copy.deepcopy(ui)
    change(bad)
    with pytest.raises(ValueError):
        validate_ui_parameters(bad, config)


def test_in_range(ui, config):
    params = validate_ui_parameters(ui, config)
    assert in_range("thermal_conductivity", 11.4, params) and not in_range("thermal_conductivity", 31, params)
    assert not in_range("duration", float("nan"), params)
