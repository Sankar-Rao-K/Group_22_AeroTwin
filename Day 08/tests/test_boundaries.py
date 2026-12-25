"""Boundaries block of the config (Ritika, 15 Dec 2026)."""
import copy

import numpy as np
import pytest

from src.physics.config import ConfigError, load_blade_spec, load_config, validate_config


@pytest.fixture()
def config():
    return load_config()


def test_partial_case_matches_baburs_proposal(config):
    p = config["boundaries"]["plate_partial"]
    # same keys and limits as config/partial_heating_proposal.json on babur_reyan (13 Dec)
    assert (p["heated_y_min_m"], p["heated_y_max_m"], p["unheated_left_boundary"]) == (0.015, 0.035, "insulated")
    assert (p["heated_y_min_m"] + p["heated_y_max_m"]) / 2 == pytest.approx(config["geometry"]["width"] / 2)


def test_partial_band_on_the_2_mm_grid(config):
    p = config["boundaries"]["plate_partial"]
    y = np.linspace(0, config["geometry"]["width"], 26)
    heated = y[(y >= p["heated_y_min_m"] - 1e-12) & (y <= p["heated_y_max_m"] + 1e-12)]
    assert len(heated) == 10 and heated[0] == pytest.approx(0.016) and heated[-1] == pytest.approx(0.034)


def test_blade_week1_surfaces(config):
    b = config["boundaries"]["blade"]
    assert b["leading_edge"] == "heating_ramp"
    assert {b["root"], b["tip"], b["other_surfaces"]} == {"insulated"}
    assert "not from a source" in b["hot_x_over_chord_basis"]
    strip_mm = b["hot_x_over_chord"] * load_blade_spec()["chord"] * 1000
    assert strip_mm == pytest.approx(4.24)


@pytest.mark.parametrize("lo,hi", [(0.035, 0.015), (0.0, 0.035), (0.015, 0.05), (0.015, 0.06), (0.02, 0.02)])
def test_bad_partial_limits_rejected(config, lo, hi):
    bad = copy.deepcopy(config)
    bad["boundaries"]["plate_partial"].update(heated_y_min_m=lo, heated_y_max_m=hi)
    with pytest.raises(ConfigError):
        validate_config(bad)


def test_unheated_part_must_be_insulated(config):
    bad = copy.deepcopy(config)
    bad["boundaries"]["plate_partial"]["unheated_left_boundary"] = "fixed_cold"
    with pytest.raises(ConfigError, match="insulated"):
        validate_config(bad)


@pytest.mark.parametrize("value", [0, -0.1, 0.6, "a lot"])
def test_bad_hot_strip_rejected(config, value):
    bad = copy.deepcopy(config)
    bad["boundaries"]["blade"]["hot_x_over_chord"] = value
    with pytest.raises(ConfigError):
        validate_config(bad)


def test_convective_is_a_mentor_question(config):
    bad = copy.deepcopy(config)
    bad["boundaries"]["blade"]["tip"] = "convective"
    with pytest.raises(ConfigError, match="convective"):
        validate_config(bad)


@pytest.mark.parametrize("path", [("boundaries",), ("boundaries", "plate_partial"), ("boundaries", "blade")])
def test_missing_parts_rejected(config, path):
    bad = copy.deepcopy(config)
    parent = bad
    for key in path[:-1]:
        parent = parent[key]
    del parent[path[-1]]
    with pytest.raises(ConfigError):
        validate_config(bad)
