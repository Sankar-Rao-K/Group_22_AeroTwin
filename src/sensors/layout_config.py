"""Team sensor layout for the inverse test on the partially heated plate (Ritika, 30 Dec 2026).

The layout lives in config/sensor_layout.json: where the mock thermocouples sit, how often they are read and how
much noise the readings get. Everything in it is a modelling choice for the Week 3 inverse test, not a measurement. Babur's readings generator and Shankar's dashboard read the same file.

Not the same as layout.py next to it: that one makes my uniform and leading-edge layouts for the 10 s snapshot
datasets in data/mock_sensors/.

    from src.sensors.layout_config import load_layout, validate_layout, sample_times
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

LAYOUT_PATH = Path(__file__).resolve().parents[2] / "config" / "sensor_layout.json"


def load_layout(path: str | Path | None = None) -> dict:
    with open(path or LAYOUT_PATH, encoding="utf-8") as f:
        return json.load(f)


def validate_layout(layout: dict, config: dict) -> list[tuple[str, float, float]]:
    """Check the layout against the plate in `config`; return (id, x_m, y_m) per sensor.

    Refuses instead of guessing: sensors must be strictly inside the plate (not on an edge, where the temperature is
    set by a boundary condition), ids must be unique, and the timing and noise must make sense.
    """
    if layout.get("plate_case") != "partial":
        raise ValueError("this layout is for the partially heated plate (plate_case = 'partial')")
    L, W = float(config["geometry"]["length"]), float(config["geometry"]["width"])
    duration = float(config["simulation"]["duration"])
    first, step = float(layout["first_sample_s"]), float(layout["sample_interval_s"])
    if not (math.isfinite(step) and step > 0 and math.isfinite(first) and 0 < first <= duration):
        raise ValueError("need 0 < first_sample_s <= duration and sample_interval_s > 0")
    noise = float(layout["noise_std_K"])
    if not (math.isfinite(noise) and noise >= 0):
        raise ValueError("noise_std_K must be zero or positive")
    sensors = layout.get("sensors") or []
    if not sensors:
        raise ValueError("no sensors in the layout")
    out, seen = [], set()
    for s in sensors:
        sid = str(s.get("id", "")).strip()
        if not sid or sid in seen:
            raise ValueError(f"sensor ids must be unique and not empty (problem with {sid!r})")
        seen.add(sid)
        x, y = float(s["x_mm"]) / 1000, float(s["y_mm"]) / 1000
        if not (math.isfinite(x) and math.isfinite(y) and 0 < x < L and 0 < y < W):
            raise ValueError(f"{sid} at ({s['x_mm']}, {s['y_mm']}) mm is not strictly inside the {L*1000:g} x {W*1000:g} mm plate")
        out.append((sid, x, y))
    return out


def sample_times(layout: dict, config: dict) -> np.ndarray:
    """Reading times in seconds: first_sample_s, then every sample_interval_s, up to the end of the run."""
    duration = float(config["simulation"]["duration"])
    first, step = float(layout["first_sample_s"]), float(layout["sample_interval_s"])
    n = int(math.floor((duration - first) / step + 1e-9)) + 1
    return np.round(first + step * np.arange(n), 9)
