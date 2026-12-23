"""The plate comparison runner, on tiny settings (Pavan, 22 Dec 2026). Checks the plumbing, not accuracy."""
import inspect
import json

import pytest

from scripts.compare_plate_runs import compare, table
from src.pinn import evaluation
from src.pinn.problems import PlatePartial2D

HAS_FOCUS = "focus" in inspect.signature(PlatePartial2D.__init__).parameters
HAS_ALIGNED = hasattr(evaluation, "evaluate_plate_aligned")


@pytest.fixture(scope="module")
def rows(tmp_path_factory):
    out = tmp_path_factory.mktemp("day12")
    return out, compare(("band", "depth"), steps=3, seed=1, out_dir=out, pde=64, boundary=32, width=16, depth=2)


def test_band_variant_is_scored(rows):
    out, rs = rows
    band = rs[0]
    assert band["variant"] == "band" and band["status"] == "smoke"
    assert {"rmse_K", "warmed_rmse_K", "final_max_abs_K", "max_abs_K", "mae_K", "rel_l2_rise"} <= set(band["legacy"])
    assert band["legacy"]["case"] == "plate_partial_2d"          # Day 13: full metrics kept, so the API can store the run
    assert all(band["legacy"][k] >= 0 for k in ("rmse_K", "warmed_rmse_K", "final_max_abs_K", "max_abs_K"))
    saved = json.loads((out / "band.json").read_text())
    assert saved["history"] and "history" not in band          # history kept in the file, not the summary


def test_aligned_scores_when_available(rows):
    band = rows[1][0]
    if HAS_ALIGNED:
        assert band["aligned"]["away_rmse_K"] >= 0
    else:
        assert band["aligned"] is None and "Babur" in band["aligned_note"]


def test_depth_variant_runs_or_says_why_not(rows):
    depth = rows[1][1]
    if HAS_FOCUS:
        assert "skipped" not in depth and depth["legacy"]["rmse_K"] >= 0
    else:
        assert "Ritika" in depth["skipped"]


def test_summary_files(rows):
    out, rs = rows
    assert len(json.loads((out / "summary.json").read_text())) == 2
    text = (out / "summary.md").read_text()
    assert text.startswith("| Variant") and "| band |" in text


def test_unknown_variant(tmp_path):
    with pytest.raises(ValueError):
        compare(("adam",), steps=1, out_dir=tmp_path)


def test_table_marks_skips():
    assert "skipped: no reason" in table([{"variant": "deepxde", "skipped": "no reason"}])
