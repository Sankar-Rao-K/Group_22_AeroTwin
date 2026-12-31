"""Train the plate PINN three ways with the same seed and score them the same way (Pavan, 22 Dec 2026).

    python -m scripts.compare_plate_runs --smoke                       # 30 steps each, checks the plumbing
    python -m scripts.compare_plate_runs --steps 6000 --seed 2026      # the real comparison, takes a while on CPU

Variants:
    band     our training loop, Ritika's original point packing (focus="band")
    depth    our training loop, Ritika's depth packing (focus="depth"); skipped if problems.py doesn't have it yet
    deepxde  DeepXDE with the same network size and loss scaling; skipped if DeepXDE isn't installed

Every variant is scored twice:
    legacy   evaluate_plate(): Babur's 2 mm grid, all 101 time levels (the Day 10 yardstick)
    aligned  evaluate_plate_aligned(): Babur's 0.5 mm grid with the band ends on nodes, at 1, 2, 5, 10 s,
             with errors near and away from the band ends; skipped if evaluation.py doesn't have it yet
Writes results/day12/<variant>.json, results/day12/summary.json and results/day12/summary.md.
Day 13: the variant files keep every legacy metric and the loss history, so scripts/submit_runs.py can store them.
Nothing here is a result until a full run has finished and someone has looked at it.
"""
from __future__ import annotations

import argparse
import inspect
import json
from pathlib import Path

from src.physics.config import load_config
from src.pinn import evaluation
from src.pinn.problems import PlatePartial2D, Sizes
from src.pinn.train import TrainConfig, train, pick_device

VARIANTS = ("band", "depth", "deepxde")
LEGACY_KEYS = ("rmse_K", "warmed_rmse_K", "final_max_abs_K", "max_abs_K")
ALIGNED_KEYS = ("rmse_K", "warmed_rmse_K", "away_rmse_K", "away_max_abs_K", "near_max_abs_K")


def score(model, config) -> dict:
    # Day 13: keep every legacy metric (case, mae_K, rel_l2_rise, hashes ...), so a run can be stored by the API.
    out = {"legacy": evaluation.evaluate_plate(model, config)["metrics"]}
    if hasattr(evaluation, "evaluate_plate_aligned"):
        m = evaluation.evaluate_plate_aligned(model, config)["metrics"]
        out["aligned"] = {k: m[k] for k in ALIGNED_KEYS}
    else:
        out["aligned"] = None
        out["aligned_note"] = "evaluate_plate_aligned() not on this branch yet (Babur, Day 12)"
    return out


def run_ours(focus: str, config: dict, steps: int, seed: int, sizes: Sizes, width: int, depth: int,
             device: str | None = None) -> dict:
    has_focus = "focus" in inspect.signature(PlatePartial2D.__init__).parameters
    if focus != "band" and not has_focus:
        return {"variant": focus, "skipped": "problems.py has no focus option yet (Ritika, Day 11-12)"}
    problem = PlatePartial2D(config, sizes, focus=focus) if has_focus else PlatePartial2D(config, sizes)
    result = train(problem, TrainConfig(adam_steps=steps, seed=seed, log_every=max(1, steps // 20),
                                        width=width, depth=depth, device=device))
    return {"variant": focus, "steps": steps, "seed": seed, "train_seconds": result.seconds,
            "device": str(pick_device(device)),
            "final_loss": result.history[-1]["total"] if result.history else None,
            **score(result.model, config), "history": result.history}


def run_deepxde(config: dict, steps: int, seed: int, out_dir: Path) -> dict:
    try:
        import deepxde  # noqa: F401
    except ImportError:
        return {"variant": "deepxde", "skipped": "DeepXDE is not installed (see docs/deepxde_setup.md)"}
    from src.pinn.deepxde_plate import run
    metrics, model = run(iterations=steps, seed=seed, out_dir=out_dir, return_model=True)
    saved = json.loads((Path(out_dir) / "deepxde_plate_2d.json").read_text(encoding="utf-8"))
    return {"variant": "deepxde", "steps": steps, "seed": seed, "train_seconds": metrics["train_seconds"],
            **score(model, config), "history": saved.get("history", [])}


def table(rows: list) -> str:
    def f(v):
        return "–" if v is None else f"{v:.2f}"
    lines = ["| Variant | Steps | Seed | train s | legacy RMSE | legacy warmed RMSE | aligned away RMSE | aligned away max | aligned near-junction max |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for r in rows:
        if "skipped" in r:
            lines.append(f"| {r['variant']} | skipped: {r['skipped']} | | | | | | | |")
            continue
        a = r.get("aligned") or {}
        lines.append(f"| {r['variant']} | {r['steps']} | {r['seed']} | {r['train_seconds']:.0f} | "
                     f"{f(r['legacy']['rmse_K'])} | {f(r['legacy']['warmed_rmse_K'])} | {f(a.get('away_rmse_K'))} | "
                     f"{f(a.get('away_max_abs_K'))} | {f(a.get('near_max_abs_K'))} |")
    return "\n".join(lines)


def compare(variants=VARIANTS, steps=6000, seed=2026, out_dir=Path("results/day12"), pde=3000, boundary=600,
            width=64, depth=4, device=None) -> list:
    config = load_config()
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for v in variants:
        if v not in VARIANTS:
            raise ValueError(f"unknown variant {v!r}; choose from {VARIANTS}")
        if v == "deepxde":
            row = run_deepxde(config, steps, seed, out_dir)
        else:
            row = run_ours(v, config, steps, seed, Sizes(pde=pde, boundary=boundary), width, depth, device)
        row["status"] = "smoke" if steps < 1000 else "training run; review before reporting"
        (out_dir / f"{v}.json").write_text(json.dumps(row, indent=2, default=float), encoding="utf-8")
        rows.append({k: val for k, val in row.items() if k != "history"})
    (out_dir / "summary.json").write_text(json.dumps(rows, indent=2, default=float), encoding="utf-8")
    (out_dir / "summary.md").write_text(table(rows) + "\n", encoding="utf-8")
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--variants", default=",".join(VARIANTS), help="comma-separated: band,depth,deepxde")
    p.add_argument("--steps", type=int, default=6000)
    p.add_argument("--seed", type=int, default=2026)
    p.add_argument("--output", type=Path, default=Path("results/day12"))
    p.add_argument("--smoke", action="store_true", help="30 steps each, to check everything runs")
    p.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto",
                   help="auto: the GPU if PyTorch sees one, otherwise the CPU (our own PINN only, not DeepXDE)")
    a = p.parse_args()
    steps = 30 if a.smoke else a.steps
    if steps < 1:
        p.error("--steps must be positive")
    rows = compare(tuple(v.strip() for v in a.variants.split(",") if v.strip()), steps, a.seed, a.output,
                   device=None if a.device == "auto" else a.device)
    print(table(rows))


if __name__ == "__main__":
    main()
