"""Reproducible aligned-grid checks with stand-ins, not trained PINN scores."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.interpolate import RegularGridInterpolator

from src.physics.config import load_config
from src.pinn.evaluation import evaluate_plate_aligned
from src.solver.plate_refinement import aligned_plate_counts, solve_partial_snapshots


class FieldModel:
    def __init__(self, snapshot):
        x, y, t, field, _ = snapshot
        self.interpolator = RegularGridInterpolator((t, y, x), field)

    def predict(self, points):
        return self.interpolator(points[:, [2, 1, 0]])


def run():
    config = load_config()
    duration = config["simulation"]["duration"]
    times = sorted(set([s for s in (1., 2., 5., 10.) if s <= duration]+[duration]))
    nx, ny = aligned_plate_counts(config, .0005)
    oracle = FieldModel(solve_partial_snapshots(config, nx, ny, .00625, times))
    legacy = FieldModel(solve_partial_snapshots(config, 51, 26, .1, times))

    class ColdModel:
        def predict(self, points):
            return np.full(len(points), config["conditions"]["initial_temperature"])

    result = {"provenance": "synthetic stand-ins; not trained model performance",
              "models": {name: evaluate_plate_aligned(model, config, sample_times=times)["metrics"]
                         for name, model in (("oracle", oracle), ("legacy_2mm", legacy),
                                             ("constant_initial", ColdModel()))}}
    assert result["models"]["oracle"]["max_abs_K"] < 1e-9
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("Day 12/aligned_evaluation_diagnostics.json"))
    args = parser.parse_args()
    result = run()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")
    for name, m in result["models"].items():
        print(f"{name}: RMSE {m['rmse_K']:.6f} K; max {m['max_abs_K']:.6f} K; away RMSE {m['away_rmse_K']:.6f} K")
