"""Why the inverse-k benchmark comes out about 4 % low with no noise (Ritika, 30 Dec 2026).

    python -m scripts.benchmark_ramp_check

scripts/benchmark_inverse_k.py fits the semi-infinite step solution
T = T0 + (Th - T0) erfc(x / (2 sqrt(alpha t))) at t = 10 s. Our heated edge doesn't jump to 800 K at t = 0: it ramps
up over heating_ramp_seconds (1 s). Long after the ramp, a linear ramp of length tau behaves like a step that started
about tau / 2 later. So this refits the zero-noise datasets twice: at t, and at t - tau / 2.
Reads data/mock_sensors/ and config/material_config.json; writes docs/inverse_k_ramp_check.json. Changes nothing else.
"""
from __future__ import annotations

import json
from pathlib import Path

from scripts.benchmark_inverse_k import fit_inverse_k, load_sensor_csv
from src.physics.config import load_config

ROOT = Path(__file__).resolve().parents[1]


def check(config: dict) -> dict:
    m, c = config["material"], config["conditions"]
    k_true, rho, cp = float(m["thermal_conductivity"]), float(m["density"]), float(m["specific_heat_capacity"])
    t0, th, tau = float(c["initial_temperature"]), float(c["hot_boundary_temperature"]), float(c["heating_ramp_seconds"])
    manifest = json.loads((ROOT / "data" / "mock_sensors" / "metadata.json").read_text(encoding="utf-8-sig"))
    rows = []
    for e in manifest:
        if e["noise_level"] != 0:
            continue
        x, _, obs = load_sensor_csv(ROOT / e["file"].replace("\\", "/"))
        t = float(e["time_s"])
        for label, t_fit in (("fit at t", t), ("fit at t - ramp/2", t - tau / 2)):
            k, rmse = fit_inverse_k(x, obs, rho, cp, t_fit, t0, th)
            rows.append({"layout": e["layout"], "fit": label, "t_fit_s": t_fit, "k_est_W_mK": round(k, 3),
                         "error_pct": round(100 * (k - k_true) / k_true, 2), "temp_rmse_K": round(rmse, 3)})
    return {"k_true_W_mK": k_true, "ramp_s": tau, "noise": "0 % datasets only", "rows": rows,
            "method": "closed-form 1D erfc fit to the 2D reference at one time; not a PINN result"}


def main():
    out = check(load_config())
    path = ROOT / "docs" / "inverse_k_ramp_check.json"
    path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    for r in out["rows"]:
        print(f"{r['layout']:<24} {r['fit']:<18} k = {r['k_est_W_mK']:.3f} W/(m K) ({r['error_pct']:+.2f} %)")


if __name__ == "__main__":
    main()
