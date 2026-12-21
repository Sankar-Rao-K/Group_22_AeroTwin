"""Plate partial-heating block in the config (Ritika, 13 Dec 2026)."""
import copy

import pytest

from src.physics.config import ConfigError, load_config, validate_config


def test_block_present_and_inside_the_plate():
    c = load_config()
    p = c["plate_partial_heating"]
    assert 0 <= p["heated_y_min"] < p["heated_y_max"] <= c["geometry"]["width"]
    assert (p["heated_y_min"] + p["heated_y_max"]) / 2 == pytest.approx(c["geometry"]["width"] / 2)   # centred


@pytest.mark.parametrize("lo,hi", [(0.035, 0.015), (-0.01, 0.02), (0.01, 0.2)])
def test_bad_limits_rejected(lo, hi):
    bad = copy.deepcopy(load_config())
    bad["plate_partial_heating"].update(heated_y_min=lo, heated_y_max=hi)
    with pytest.raises(ConfigError):
        validate_config(bad)
