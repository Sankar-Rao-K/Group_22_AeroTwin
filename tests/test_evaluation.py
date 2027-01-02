"""Evaluation against Babur's reference solvers (Pavan, 20 Dec 2026)."""
import numpy as np
import pytest
from scipy.interpolate import RegularGridInterpolator

from src.physics.config import load_config
from src.pinn.evaluation import evaluate_plate, evaluate_rod
from src.solver.solver_1d import solve_1d
from src.solver.solver_2d import solve_2d


class Oracle:
    """Stands in for a trained model: returns the reference itself (inputs x..., t)."""

    def __init__(self, axes, field):
        self.f = RegularGridInterpolator(axes, field)

    def predict(self, X):
        X = np.asarray(X)
        return self.f(np.column_stack((X[:, -1], *[X[:, i] for i in range(X.shape[1] - 2, -1, -1)])))


class Cold:
    """A model that never heats up: 300 K everywhere."""

    def predict(self, X):
        return np.full(len(X), 300.0)


@pytest.fixture(scope="module")
def config():
    return load_config()


def test_rod_oracle_has_no_error(config):
    x, t, H = solve_1d(config, nx=101, requested_dt=0.1)
    m = evaluate_rod(Oracle((t, x), H), config)["metrics"]
    assert m["shape"] == [101, 101] and m["max_abs_K"] < 1e-9 and m["warmed_rmse_K"] < 1e-9


def test_plate_oracle_has_no_error_and_uses_the_partial_band(config):
    partial = config["boundaries"]["plate_partial"]
    x, y, t, H = solve_2d(config, 51, 26, 0.1, partial=partial)
    out = evaluate_plate(Oracle((t, y, x), H), config)
    m = out["metrics"]
    assert m["case"] == "plate_partial_2d" and m["shape"] == [101, 26, 51]
    assert m["max_abs_K"] < 1e-9
    last = out["reference_K"][-1]
    assert last[:, 0].max() == pytest.approx(800) and last[0, 0] < 800   # unheated corner of the hot edge stays cooler


def test_cold_model_is_wrong_only_where_heat_went(config):
    m = evaluate_plate(Cold(), config)["metrics"]
    assert m["max_abs_K"] == pytest.approx(500)                # 800 K on the heated band vs 300 K
    assert m["warmed_share"] < 0.2                             # most of the plate never warms in 10 s
    assert m["warmed_rmse_K"] > 2 * m["rmse_K"]                # the average over all nodes hides the error
    assert m["final_max_abs_K"] == pytest.approx(500)


def test_whole_edge_case_on_request(config):
    m = evaluate_plate(Cold(), config, partial={})["metrics"]
    assert m["case"] == "plate_default_2d"
