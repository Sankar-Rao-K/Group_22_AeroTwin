"""Inverse problem plumbing (Pavan, 25 Dec 2026). A few training steps only: checks the wiring, not the answer."""
import csv

import numpy as np
import pytest

from src.physics.config import load_config
from src.physics.derived import alpha as alpha_of
from src.pinn.inverse import estimate_alpha, load_readings, readings_to_data
from src.pinn.problems import Sizes
from src.pinn.train import TrainConfig
from src.solver.solver_2d import solve_2d


@pytest.fixture(scope="module")
def config():
    return load_config()


@pytest.fixture(scope="module")
def rows(config):
    """Clean readings from Babur's 2 mm reference at a few nodes in the band (no noise, no interpolation)."""
    x, y, t, H = solve_2d(config, 51, 26, .1, partial=config["boundaries"]["plate_partial"])
    out = []
    for i, j in [(1, 12), (2, 12), (4, 12), (2, 14)]:               # x = 2, 4, 8 mm; y = 24, 28 mm
        for k in range(10, len(t), 10):                              # every 1 s
            out.append({"sensor": f"N{i}_{j}", "x_m": x[i], "y_m": y[j], "t_s": t[k], "T_K": H[k, j, i]})
    return out


def test_readings_to_data_columns_and_units(config, rows):
    X, T = readings_to_data(rows, config)
    assert X.shape == (40, 3) and T.shape == (40,)
    assert X[0].tolist() == pytest.approx([0.002, 0.024, 1.0])
    assert 300 <= T.min() and T.max() <= 800


@pytest.mark.parametrize("bad", [{"x_m": -0.001}, {"y_m": 0.06}, {"t_s": 0.0}, {"t_s": 11.0}, {"T_K": float("nan")}])
def test_bad_readings_are_refused(config, rows, bad):
    with pytest.raises(ValueError):
        readings_to_data([dict(rows[0], **bad)] + rows[1:], config)
    with pytest.raises(ValueError):
        readings_to_data([], config)


def test_csv_with_extra_columns(tmp_path, rows):
    path = tmp_path / "r.csv"
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["sensor", "x_m", "y_m", "t_s", "T_clean_K", "T_K"])
        w.writeheader()
        w.writerows({**r, "T_clean_K": r["T_K"]} for r in rows)
    back = load_readings(path)
    assert len(back) == 40 and back[3]["T_K"] == pytest.approx(rows[3]["T_K"])
    (tmp_path / "bad.csv").write_text("sensor,x_m,y_m,t_s\nA,0.01,0.02,1\n")
    with pytest.raises(ValueError):
        load_readings(tmp_path / "bad.csv")


def test_alpha_is_trained_and_reported(config, rows):
    cfg = TrainConfig(adam_steps=4, log_every=1, seed=0)
    out = estimate_alpha(config, readings_to_data(rows, config), cfg, sizes=Sizes(pde=200, boundary=40))
    true = alpha_of(config)
    assert out["alpha_initial"] == pytest.approx(2 * true)
    assert np.isfinite(out["alpha_estimated"]) and out["alpha_estimated"] != pytest.approx(out["alpha_initial"], rel=1e-9)
    assert len(out["alpha_history"]) == 4 and {"pde", "dirichlet", "neumann", "data"} <= set(out["history"][0])
    m = config["material"]
    assert out["k_if_rho_cp_known_W_mK"] == pytest.approx(out["alpha_estimated"] * m["density"] * m["specific_heat_capacity"])
    with pytest.raises(ValueError):
        estimate_alpha(config, readings_to_data(rows, config), cfg, alpha_factor=0)
