"""Load and check the shared configuration (Ritika, 11-15 Dec 2026).

Every module reads its numbers from config/material_config.json through
load_config(), so nobody hard-codes a value that later changes.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
MATERIAL_CONFIG = ROOT / "config" / "material_config.json"
BLADE_SPEC = ROOT / "config" / "blade_spec.json"


class ConfigError(ValueError):
    """A value is missing or physically impossible."""


# Boundary types the solvers support today (Babur's solver accepts only insulated top/bottom).
SUPPORTED_BOUNDARIES = {
    "left_boundary": {"heating_ramp"},
    "right_boundary": {"fixed_cold"},
    "top_boundary": {"insulated"},
    "bottom_boundary": {"insulated"},
}

# Week 1 blade surfaces (docs/boundary_conditions.md). Convective conditions come later.
BLADE_SURFACES = {
    "leading_edge": {"heating_ramp"},
    "root": {"insulated"},
    "tip": {"insulated"},
    "other_surfaces": {"insulated"},
}


def _positive(value: Any, name: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ConfigError(f"{name} must be a number, got {value!r}") from exc
    if not math.isfinite(number) or number <= 0:
        raise ConfigError(f"{name} must be a finite positive number, got {value!r}")
    return number


def validate_config(config: dict) -> dict:
    """Return the config unchanged if every value makes physical sense."""
    for block in ("material", "geometry", "conditions", "simulation"):
        if block not in config:
            raise ConfigError(f"missing block '{block}'")
    m, g, c, s = (config[b] for b in ("material", "geometry", "conditions", "simulation"))
    for key in ("thermal_conductivity", "density", "specific_heat_capacity"):
        _positive(m.get(key), f"material.{key}")
    for key in ("length", "width"):
        _positive(g.get(key), f"geometry.{key}")
    t0 = _positive(c.get("initial_temperature"), "conditions.initial_temperature")
    hot = _positive(c.get("hot_boundary_temperature"), "conditions.hot_boundary_temperature")
    cold = _positive(c.get("cold_boundary_temperature", t0), "conditions.cold_boundary_temperature")
    _positive(c.get("heating_ramp_seconds"), "conditions.heating_ramp_seconds")
    _positive(s.get("duration"), "simulation.duration")
    if hot < t0:
        raise ConfigError("hot boundary temperature must not be below the initial temperature")
    if abs(cold - t0) > 1e-9:
        raise ConfigError("cold boundary temperature must equal the initial temperature")
    if config.get("status") == "sourced" and not str(m.get("source", "")).strip():
        raise ConfigError("status is 'sourced' but material.source is empty")
    for key, allowed in SUPPORTED_BOUNDARIES.items():
        if c.get(key) not in allowed:
            raise ConfigError(f"conditions.{key} must be one of {sorted(allowed)}, got {c.get(key)!r}")
    validate_boundaries(config.get("boundaries"), float(g["width"]))
    return config


def validate_boundaries(b: dict | None, width: float) -> dict:
    """Check the boundaries block: the partly heated plate edge and the Week 1 blade surfaces."""
    if not isinstance(b, dict):
        raise ConfigError("missing block 'boundaries' (see docs/boundary_conditions.md)")
    p = b.get("plate_partial")
    if not isinstance(p, dict):
        raise ConfigError("boundaries.plate_partial is missing")
    lo = _positive(p.get("heated_y_min_m"), "boundaries.plate_partial.heated_y_min_m")
    hi = _positive(p.get("heated_y_max_m"), "boundaries.plate_partial.heated_y_max_m")
    # strict, like Babur's heated_mask: a band touching a corner would not be a different case
    if not 0 < lo < hi < width:
        raise ConfigError(f"boundaries.plate_partial needs 0 < heated_y_min_m < heated_y_max_m < width ({width} m)")
    if p.get("unheated_left_boundary") != "insulated":
        raise ConfigError("boundaries.plate_partial.unheated_left_boundary must be 'insulated'")
    blade = b.get("blade")
    if not isinstance(blade, dict):
        raise ConfigError("boundaries.blade is missing")
    for surface, allowed in BLADE_SURFACES.items():
        value = blade.get(surface)
        if value == "convective":
            raise ConfigError(f"boundaries.blade.{surface}: convective conditions need h and a gas temperature; "
                              "not supported in Week 1")
        if value not in allowed:
            raise ConfigError(f"boundaries.blade.{surface} must be one of {sorted(allowed)}, got {value!r}")
    fraction = _positive(blade.get("hot_x_over_chord"), "boundaries.blade.hot_x_over_chord")
    if fraction > 0.5:
        raise ConfigError("boundaries.blade.hot_x_over_chord above 0.5 would heat more than the front half of the blade")
    return b


def validate_blade_spec(spec: dict) -> dict:
    """Check config/blade_spec.json: positive sizes, a symmetric NACA 00xx profile, a source."""
    for key in ("chord", "span"):
        _positive(spec.get(key), f"blade_spec.{key}")
    code = str(spec.get("profile", "")).upper().replace("NACA", "").strip()
    if len(code) != 4 or not code.isdigit() or code[:2] != "00":
        raise ConfigError(f"blade_spec.profile must be a symmetric NACA 00xx code, got {spec.get('profile')!r}")
    if not 0 < int(code[2:]) < 40:
        raise ConfigError("blade_spec.profile thickness must be between 1 and 39 % of the chord")
    if not str(spec.get("source", "")).strip():
        raise ConfigError("blade_spec.source must say where chord and span come from")
    return spec


def load_blade_spec(path: str | Path | None = None) -> dict:
    with Path(path or BLADE_SPEC).open(encoding="utf-8") as f:
        return validate_blade_spec(json.load(f))


def load_config(path: str | Path | None = None) -> dict:
    with Path(path or MATERIAL_CONFIG).open(encoding="utf-8") as f:
        return validate_config(json.load(f))
