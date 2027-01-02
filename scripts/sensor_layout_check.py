"""Do the mock sensors see anything worth measuring? (Ritika, 30 Dec 2026)

    python -m scripts.sensor_layout_check

For each sensor in config/sensor_layout.json, using Babur's aligned 1 mm reference for the partial plate:
1. checks that the sensor sits exactly on a grid node, so no interpolation is involved
2. reports the temperature rise at 2, 5 and 10 s, and the first reading time at which the rise is larger than the
   noise level
3. reruns the reference with alpha 10 % higher (conductivity x 1.1) and reports how much each sensor changes. That
   change, compared with the noise, says how much each sensor can tell us about alpha.
Writes docs/sensor_layout_check.json and docs/sensor_layout.png. Nothing in the model changes.
"""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path

import numpy as np

from src.physics.config import load_config
from src.sensors.layout_config import load_layout, sample_times, validate_layout
from src.solver.plate_refinement import solve_aligned_plate

CHECK_TIMES_S = (2.0, 5.0, 10.0)
ALPHA_FACTOR = 1.1


def node_index(axis, value, tol=1e-9):
    """Index of the grid node at `value`; refuses if the value isn't on a node."""
    i = int(np.argmin(np.abs(axis - value)))
    if abs(axis[i] - value) > tol:
        raise ValueError(f"{value * 1000:g} mm is not on a node of this grid")
    return i


def frame_index(t, time_s, tol=1e-9):
    k = int(np.argmin(np.abs(t - time_s)))
    if abs(t[k] - time_s) > tol:
        raise ValueError(f"t = {time_s} s is not a stored frame")
    return k


def sensor_series(reference, sensors, times):
    """Temperatures (K) at each sensor node and each reading time: shape (sensors, times)."""
    x, y, t, H = reference
    frames = [frame_index(t, s) for s in times]
    return np.array([[H[k, node_index(y, ys), node_index(x, xs)] for k in frames] for _, xs, ys in sensors])


def check(config, layout):
    sensors = validate_layout(layout, config)
    t0 = float(config["conditions"]["initial_temperature"])
    noise = float(layout["noise_std_K"])
    times = sample_times(layout, config)
    base = solve_aligned_plate(config)
    hot = copy.deepcopy(config)
    hot["material"]["thermal_conductivity"] *= ALPHA_FACTOR          # rho and cp unchanged, so alpha x 1.1
    faster = solve_aligned_plate(hot)
    T = sensor_series(base, sensors, times)
    T_fast = sensor_series(faster, sensors, times)
    checks = sensor_series(base, sensors, CHECK_TIMES_S)
    rows = []
    for i, (sid, xs, ys) in enumerate(sensors):
        rise = T[i] - t0
        above = np.where(rise > noise)[0]
        shift = T_fast[i] - T[i]
        rows.append({
            "id": sid, "x_mm": round(xs * 1000, 6), "y_mm": round(ys * 1000, 6),
            "rise_K": {f"{s:g}s": round(float(v - t0), 3) for s, v in zip(CHECK_TIMES_S, checks[i])},
            "first_reading_above_noise_s": float(times[above[0]]) if len(above) else None,
            "alpha_plus_10pct_change_at_10s_K": round(float(shift[-1]), 3),
            "alpha_plus_10pct_largest_change_K": round(float(np.max(np.abs(shift))), 3),
            "largest_change_over_noise": round(float(np.max(np.abs(shift)) / noise), 2) if noise > 0 else None,
        })
    x, y, _, H = base
    return {
        "method": "Babur's aligned 1 mm finite-difference reference for the partial plate, read at sensor nodes; "
                  "not a PINN result and not a measurement",
        "grid_nodes": [len(x), len(y)], "frames": int(H.shape[0]),
        "noise_std_K": noise, "readings_per_sensor": int(len(times)),
        "reading_times_s": [float(times[0]), float(times[-1])],
        "alpha_factor_for_sensitivity": ALPHA_FACTOR,
        "sensors": rows,
    }, base, T, times


def plot(path, summary, base, T, times):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    x, y, _, H = base
    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 3.6), gridspec_kw={"width_ratios": [1.25, 1]})
    im = a.imshow(H[-1], origin="lower", extent=[0, x[-1] * 1000, 0, y[-1] * 1000], cmap="inferno", vmin=300, vmax=800)
    a.set_xlim(0, 40)
    for s in summary["sensors"]:
        a.plot(s["x_mm"], s["y_mm"], "o", ms=6, mfc="#22d3ee", mec="black")
        a.annotate(s["id"], (s["x_mm"], s["y_mm"]), xytext=(4, 4), textcoords="offset points", color="white", fontsize=8)
    a.set_xlabel("x (mm), heated band on the left edge"); a.set_ylabel("y (mm)"); a.set_title("Reference at 10 s (left 40 mm)")
    fig.colorbar(im, ax=a, label="K")
    for s, row in zip(summary["sensors"], T):
        b.plot(times, row, ".-", ms=3, label=s["id"])
    b.set_xlabel("t (s)"); b.set_ylabel("T (K)"); b.set_title("At the sensors (no noise)")
    b.legend(fontsize=7, ncol=2); b.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--layout", type=Path, default=None)
    p.add_argument("--output", type=Path, default=Path("docs"))
    a = p.parse_args()
    config = load_config()
    summary, base, T, times = check(config, load_layout(a.layout))
    a.output.mkdir(parents=True, exist_ok=True)
    (a.output / "sensor_layout_check.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    plot(a.output / "sensor_layout.png", summary, base, T, times)
    for s in summary["sensors"]:
        print(f"{s['id']} ({s['x_mm']:g}, {s['y_mm']:g}) mm: rise {s['rise_K']}, above noise from "
              f"{s['first_reading_above_noise_s']} s, alpha +10 %: {s['alpha_plus_10pct_largest_change_K']} K at most")


if __name__ == "__main__":
    main()
