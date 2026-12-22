"""Audit the reference comparison pipeline, or evaluate a grid-aligned prediction NPZ.

Without --prediction, the cold baseline and exact-reference oracle are synthetic diagnostics,
not a PINN training run. The NPZ must use x_m,time_s,[y_m],prediction_K.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.interpolate import RegularGridInterpolator

from src.physics.config import load_config
from src.pinn.evaluation import evaluate_plate, evaluate_rod
from src.solver.solver_1d import solve_1d
from src.solver.solver_2d import solve_2d


class GridPrediction:
    def __init__(self, axes, values):
        self.interpolate = RegularGridInterpolator(axes,values,bounds_error=True)

    def predict(self, X):
        return self.interpolate(X[:, ::-1])


class ColdBaseline:
    def __init__(self, t0):
        self.t0 = t0

    def predict(self, X):
        return np.full(len(X),self.t0)


def run(case, prediction=None):
    cfg = load_config()
    if case == "rod":
        x,t,ref = solve_1d(cfg,101,.1)
        axes, names, evaluate = (t,x), ("time_s","x_m"), evaluate_rod
    else:
        x,y,t,ref = solve_2d(cfg,51,26,.1,partial=cfg["boundaries"]["plate_partial"])
        axes, names, evaluate = (t,y,x), ("time_s","y_m","x_m"), evaluate_plate
    if prediction is None:
        cold = evaluate(ColdBaseline(cfg["conditions"]["initial_temperature"]),cfg)["metrics"]
        oracle = evaluate(GridPrediction(axes,ref),cfg)["metrics"]
        return {"case":case,"source":"synthetic comparator diagnostics, not a trained PINN",
                "training_run":False,"cold_baseline":cold,"exact_reference_oracle":oracle}
    with np.load(prediction,allow_pickle=False) as data:
        for key, axis in zip(names,axes):
            if key not in data or not np.array_equal(data[key],axis):
                raise ValueError(f"{key} must exactly match solver grid")
        if "prediction_K" not in data:
            raise ValueError("prediction_K is required")
        values = np.asarray(data["prediction_K"],dtype=float)
        if values.shape != ref.shape or not np.isfinite(values).all():
            raise ValueError("prediction_K shape or values invalid")
    return {"case":case,"source":"user-supplied prediction; training provenance not verified",
            "training_run":False,"metrics":evaluate(GridPrediction(axes,values),cfg)["metrics"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case",choices=["rod","plate"],default="rod")
    parser.add_argument("--prediction",type=Path)
    parser.add_argument("--output",type=Path)
    args = parser.parse_args()
    try:
        result = run(args.case,args.prediction)
    except (ValueError,OSError) as exc:
        parser.error(str(exc))
    output = json.dumps(result,indent=2,allow_nan=False)
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(output+"\n",encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
