"""How long will the full training runs take on this computer? (Pavan, 31 Dec 2026)

    python -m scripts.timing_run                 # 200 steps each for the rod and the partial plate
    python -m scripts.timing_run --device cuda   # force the GPU (fails if PyTorch sees none)

Trains each problem for a few steps with the same settings as the full runs (TrainConfig defaults, default point
counts), measures the seconds per step, and projects the time for 3000 and 6000 steps. The models it trains mean
nothing: this is a stopwatch. Writes results/timing.json (not committed).
"""
from __future__ import annotations

import argparse
import json
import os
import platform
from pathlib import Path

import torch

from src.physics.config import load_config
from src.pinn.problems import PlatePartial2D, Rod1D
from src.pinn.train import TrainConfig, pick_device, train

PROBLEMS = {"rod": Rod1D, "plate_partial": PlatePartial2D}
PROJECT_STEPS = (3000, 6000)


def projection(seconds: float, steps: int) -> dict:
    """Seconds per step and projected minutes for the full step counts."""
    if steps < 1 or seconds < 0:
        raise ValueError("need steps >= 1 and seconds >= 0")
    per = seconds / steps
    return {"seconds_per_step": per, **{f"minutes_for_{n}_steps": per * n / 60 for n in PROJECT_STEPS}}


def hardware(device: torch.device) -> dict:
    info = {"device": str(device), "torch": torch.__version__, "python": platform.python_version(),
            "cpu_threads": torch.get_num_threads(), "machine": platform.machine(), "os": platform.system()}
    if device.type == "cuda":
        info["gpu"] = torch.cuda.get_device_name(device)
    return info


def time_problem(name: str, config: dict, steps: int, device: str | None, sizes=None) -> dict:
    problem = PROBLEMS[name](config, sizes)
    res = train(problem, TrainConfig(adam_steps=steps, seed=0, log_every=max(1, steps), device=device))
    return {"problem": name, "steps": steps, "seconds": res.seconds, **projection(res.seconds, steps)}


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--steps", type=int, default=200)
    p.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto")
    p.add_argument("--output", type=Path, default=Path("results/timing.json"))
    a = p.parse_args()
    device = None if a.device == "auto" else a.device
    config = load_config()
    out = {"note": "stopwatch only: the models trained here are not results", **hardware(pick_device(device)),
           "rows": [time_problem(n, config, a.steps, device) for n in PROBLEMS]}
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"device {out['device']}{' (' + out['gpu'] + ')' if 'gpu' in out else ''}, torch {out['torch']}, {out['cpu_threads']} CPU threads")
    for r in out["rows"]:
        print(f"{r['problem']:<14} {r['seconds_per_step'] * 1000:7.1f} ms/step -> 3000 steps ~{r['minutes_for_3000_steps']:.0f} min, "
              f"6000 steps ~{r['minutes_for_6000_steps']:.0f} min")
    print(f"Saved {a.output}. The plate comparison trains 2 of our set-ups (band, depth) plus DeepXDE per seed.")


if __name__ == "__main__":
    main()
