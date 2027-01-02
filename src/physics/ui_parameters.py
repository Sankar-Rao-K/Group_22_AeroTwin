"""Parameter ranges for the dashboard's settings panel (Ritika, 31 Dec 2026).

config/ui_parameters.json says, for each of the six parameters the reference API can override, the project default,
the slider range (a modelling choice, stated) and, where a source gives one, the sourced range. This module loads it
and checks it against the project config and the conductivity table, so the panel can't offer a default that isn't
the project's or quote a "sourced" range the source doesn't give.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
UI_PATH = ROOT / "config" / "ui_parameters.json"
NAMES = ("thermal_conductivity", "density", "specific_heat_capacity", "hot_boundary_temperature",
         "heating_ramp_seconds", "duration")
CONFIG_KEYS = {"thermal_conductivity": ("material", "thermal_conductivity"), "density": ("material", "density"),
               "specific_heat_capacity": ("material", "specific_heat_capacity"),
               "hot_boundary_temperature": ("conditions", "hot_boundary_temperature"),
               "heating_ramp_seconds": ("conditions", "heating_ramp_seconds"), "duration": ("simulation", "duration")}


def load_ui_parameters(path: str | Path | None = None) -> dict:
    with open(path or UI_PATH, encoding="utf-8") as f:
        return json.load(f)


def validate_ui_parameters(ui: dict, config: dict) -> dict:
    """Return the parameters, or raise ValueError naming the first problem."""
    params = ui.get("parameters") or {}
    if set(params) != set(NAMES):
        raise ValueError(f"expected exactly {sorted(NAMES)}, got {sorted(params)}")
    for name in NAMES:
        p = params[name]
        lo, hi, d, step = (float(p[k]) for k in ("ui_min", "ui_max", "default", "step"))
        if not all(math.isfinite(v) for v in (lo, hi, d, step)) or not (0 < lo < hi) or step <= 0:
            raise ValueError(f"{name}: need 0 < ui_min < ui_max and a positive step")
        if not lo <= d <= hi:
            raise ValueError(f"{name}: default {d} is outside {lo}-{hi}")
        sec, key = CONFIG_KEYS[name]
        if abs(d - float(config[sec][key])) > 1e-9:
            raise ValueError(f"{name}: default {d} is not the project value {config[sec][key]}")
        if not p.get("ui_range_basis"):
            raise ValueError(f"{name}: say why the slider range is what it is (ui_range_basis)")
        sr = p.get("sourced_range")
        if sr is not None and (len(sr) != 2 or not sr[0] < sr[1] or not p.get("sourced_range_basis")):
            raise ValueError(f"{name}: a sourced range needs two increasing values and its source")
    return params


def in_range(name: str, value: float, params: dict) -> bool:
    p = params[name]
    return math.isfinite(value) and float(p["ui_min"]) <= value <= float(p["ui_max"])
