"""Tests for the shared config and its checks (Ritika, 11 Dec 2026)."""
import copy
import json

import pytest

from src.physics.config import ConfigError, load_config, validate_config


@pytest.fixture()
def config():
    return load_config()


def test_file_loads_and_is_marked_provisional(config):
    assert config["status"] == "provisional"
    assert config["geometry"]["length"] == 0.1 and config["simulation"]["duration"] == 10.0


@pytest.mark.parametrize("block,key,value", [
    ("material", "density", -1),
    ("material", "thermal_conductivity", float("nan")),
    ("material", "specific_heat_capacity", "five hundred"),
    ("geometry", "length", 0),
    ("conditions", "hot_boundary_temperature", 250.0),
    ("conditions", "cold_boundary_temperature", 310.0),
    ("conditions", "heating_ramp_seconds", 0),
    ("simulation", "duration", -10),
])
def test_bad_values_are_rejected(config, block, key, value):
    bad = copy.deepcopy(config)
    bad[block][key] = value
    with pytest.raises(ConfigError):
        validate_config(bad)


def test_boundary_types_are_written_down(config):
    c = config["conditions"]
    assert (c["left_boundary"], c["right_boundary"]) == ("heating_ramp", "fixed_cold")
    assert c["top_boundary"] == c["bottom_boundary"] == "insulated"


@pytest.mark.parametrize("key,value", [("top_boundary", None), ("bottom_boundary", "fixed_cold"), ("left_boundary", "open")])
def test_unsupported_or_missing_boundary_type_is_rejected(config, key, value):
    bad = copy.deepcopy(config)
    if value is None:
        del bad["conditions"][key]
    else:
        bad["conditions"][key] = value
    with pytest.raises(ConfigError, match=key):
        validate_config(bad)


def test_missing_block_is_rejected(config):
    bad = copy.deepcopy(config)
    del bad["conditions"]
    with pytest.raises(ConfigError, match="conditions"):
        validate_config(bad)


def test_load_from_another_file(tmp_path, config):
    other = copy.deepcopy(config)
    other["geometry"]["length"] = 0.2
    path = tmp_path / "other.json"
    path.write_text(json.dumps(other))
    assert load_config(path)["geometry"]["length"] == 0.2
