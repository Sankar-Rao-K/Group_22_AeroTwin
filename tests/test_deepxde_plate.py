"""DeepXDE plate comparison: runs end to end on a few iterations (Pavan, 21 Dec 2026).

Checks the code path only. Skipped where DeepXDE isn't installed.
"""
import json
import os

import pytest

os.environ.setdefault("DDE_BACKEND", "pytorch")
dde = pytest.importorskip("deepxde")

from src.pinn.deepxde_plate import run


def test_backend_is_pytorch():
    assert dde.backend.backend_name == "pytorch"


def test_short_run_is_judged_like_our_own_pinn(tmp_path):
    metrics = run(iterations=5, seed=1, out_dir=tmp_path)
    saved = json.loads((tmp_path / "deepxde_plate_2d.json").read_text())
    assert saved["metrics"]["case"] == "deepxde_plate_2d" and saved["history"]
    assert metrics["shape"] == [101, 26, 51]                    # Babur's 2 mm grid, same as evaluate_plate
    for key in ("max_abs_K", "rmse_K", "warmed_rmse_K", "final_max_abs_K", "rel_l2_rise"):
        assert key in metrics and metrics[key] >= 0
    assert metrics["status"] == "smoke" and metrics["backend"] == "pytorch"
