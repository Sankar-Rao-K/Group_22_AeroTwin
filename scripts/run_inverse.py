"""Estimate alpha from mock sensor readings with the plate PINN (Pavan, 25 Dec 2026).

    python -m scripts.run_inverse results/sensors/readings_seed0.csv --smoke          # 30 steps: checks it runs
    python -m scripts.run_inverse results/sensors/readings_seed0.csv --steps 6000 --seed 2026

Make the readings first with Babur's scripts.make_sensor_readings. Writes results/inverse/<name>.json (not committed).
A smoke run only shows that the code runs; its alpha means nothing.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from src.physics.config import load_config
from src.pinn.inverse import estimate_alpha, load_readings, readings_to_data
from src.pinn.train import TrainConfig, pick_device

SMOKE_STEPS = 30


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("readings", type=Path)
    p.add_argument("--steps", type=int, default=6000)
    p.add_argument("--seed", type=int, default=2026)
    p.add_argument("--alpha-factor", type=float, default=2.0)
    p.add_argument("--focus", choices=("band", "depth"), default="band")
    p.add_argument("--smoke", action="store_true", help=f"{SMOKE_STEPS} steps, to check everything runs")
    p.add_argument("--output", type=Path, default=Path("results/inverse"))
    p.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto", help="auto: the GPU if PyTorch sees one")
    a = p.parse_args()
    config = load_config()
    data = readings_to_data(load_readings(a.readings), config)
    steps = SMOKE_STEPS if a.smoke else a.steps
    cfg = TrainConfig(adam_steps=steps, seed=a.seed, log_every=max(1, steps // 30),
                      device=None if a.device == "auto" else a.device)
    out = estimate_alpha(config, data, cfg, alpha_factor=a.alpha_factor, focus=a.focus)
    out.pop("model")
    out["status"] = "smoke" if a.smoke else "trained"
    out["device"] = str(pick_device(cfg.device))
    out["readings_file"] = str(a.readings)
    a.output.mkdir(parents=True, exist_ok=True)
    name = f"inverse_plate_{'smoke' if a.smoke else f'seed{a.seed}'}.json"
    (a.output / name).write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"alpha: start {out['alpha_initial']:.4e}, estimate {out['alpha_estimated']:.4e}, configured "
          f"{out['alpha_configured']:.4e} ({out['alpha_error_pct']:+.1f} %), {out['readings']} readings, "
          f"{steps} steps, {out['train_seconds']:.0f} s -> {a.output / name}")
    if a.smoke:
        print("Smoke run: checks the code runs. Don't report this alpha.")


if __name__ == "__main__":
    main()
