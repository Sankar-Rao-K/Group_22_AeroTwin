"""Train the partly heated plate PINN (Day 10) and compare it with Babur's 2D reference.

    python -m scripts.train_day10_plate --steps 500 --seed 2026          # smoke run, about 20 s on 2 CPU cores
    python -m scripts.train_day10_plate --steps 6000 --lbfgs 500 --seed 2026

Writes results/day10/day10_plate.pt (weights) and results/day10/day10_plate.json (metrics and loss history).
Nothing here is a result until the run has finished and the metrics have been reviewed.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import torch

from src.physics.config import load_config
from src.pinn.evaluation import evaluate_plate
from src.pinn.problems import PlatePartial2D, Sizes
from src.pinn.train import TrainConfig, train


def run(steps: int, seed: int, lbfgs: int, out_dir: Path, pde: int = 3000, boundary: int = 600) -> dict:
    config = load_config()
    problem = PlatePartial2D(config, Sizes(pde=pde, boundary=boundary))
    cfg = TrainConfig(adam_steps=steps, lbfgs_steps=lbfgs, seed=seed, log_every=max(1, steps // 20))
    result = train(problem, cfg, verbose=True)
    evaluation = evaluate_plate(result.model, config)
    metrics = evaluation["metrics"]
    metrics.update({"seed": seed, "adam_steps": steps, "lbfgs_steps": lbfgs, "pde_points": pde,
                    "boundary_points": boundary, "train_seconds": result.seconds,
                    "heated_band_m": [config["boundaries"]["plate_partial"]["heated_y_min_m"],
                                      config["boundaries"]["plate_partial"]["heated_y_max_m"]],
                    "status": "smoke" if steps < 1000 else "training run; review before reporting"})
    out_dir.mkdir(parents=True, exist_ok=True)
    m = result.model
    torch.save({"state_dict": m.state_dict(), "lower": m.lower.cpu(), "upper": m.upper.cpu(), "t0": m.t0, "dT": m.dT,
                "width": cfg.width, "depth": cfg.depth}, out_dir / "day10_plate.pt")
    (out_dir / "day10_plate.json").write_text(json.dumps({"metrics": metrics, "history": result.history}, indent=2),
                                              encoding="utf-8")
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(description="Train the Day 10 plate PINN and compare it with the 2D reference.")
    parser.add_argument("--steps", type=int, default=500, help="Adam steps (500 = smoke run)")
    parser.add_argument("--lbfgs", type=int, default=0, help="L-BFGS iterations after Adam")
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--output", type=Path, default=Path("results/day10"))
    args = parser.parse_args()
    if args.steps < 1 or args.lbfgs < 0:
        parser.error("--steps must be positive and --lbfgs not negative")
    print(json.dumps(run(args.steps, args.seed, args.lbfgs, args.output), indent=2))


if __name__ == "__main__":
    main()
