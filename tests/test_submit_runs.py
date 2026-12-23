"""Storing plate-comparison results through the API (Pavan, 23 Dec 2026). Tiny runs; checks plumbing only."""
import json

import pytest
from fastapi.testclient import TestClient

from api.database import validate_payload
from api.main import create_app
from scripts.compare_plate_runs import compare
from scripts.submit_runs import submit
from src.pinn.run_records import clean_history, payload_from_result

LEGACY = {"case": "plate_partial_2d", "mae_K": 1.0, "rmse_K": 2.0, "max_abs_K": 9.0, "rel_l2_rise": 0.1}


def row(**kw):
    base = {"variant": "band", "steps": 6000, "seed": 2026, "status": "training run; review before reporting",
            "train_seconds": 12.0, "legacy": LEGACY, "aligned": None, "history": [{"step": 1, "total": 3.0}, {"step": 100, "total": 0.5}]}
    base.update(kw)
    return base


def test_payload_passes_the_apis_own_check():
    p = payload_from_result(row())
    validate_payload(p)
    assert p["metrics"]["variant"] == "band" and p["metrics"]["adam_steps"] == 6000 and p["metrics"]["seed"] == 2026


def test_deepxde_step_zero_and_bad_records_are_dropped():
    h = clean_history([{"step": 0, "total": 5.0}, {"step": 500, "total": 1.0}, {"step": 500, "total": 0.9},
                       {"step": 1000, "total": float("nan")}, {"step": 1500, "total": 0.2}])
    assert [r["step"] for r in h] == [500, 1500]


def test_smoke_runs_are_refused_unless_asked():
    with pytest.raises(ValueError, match="smoke"):
        payload_from_result(row(status="smoke", steps=30))
    assert payload_from_result(row(status="smoke", steps=30), allow_smoke=True)["metrics"]["status"] == "smoke"


def test_old_results_without_full_metrics_get_a_clear_message():
    with pytest.raises(ValueError, match="re-run"):
        payload_from_result(row(legacy={"rmse_K": 2.0}))
    with pytest.raises(ValueError, match="skipped"):
        payload_from_result({"variant": "depth", "skipped": "no focus option"})


@pytest.fixture(scope="module")
def results(tmp_path_factory):
    out = tmp_path_factory.mktemp("cmp")
    compare(("band",), steps=3, seed=1, out_dir=out, pde=64, boundary=32, width=16, depth=2)
    return out


def test_dry_run_sends_nothing(results):
    sent = []
    rep = submit(results, allow_smoke=True, dry_run=True, post=lambda u, p: sent.append(p))
    assert sent == [] and rep[0]["result"].startswith("valid")
    assert {r["variant"]: r["result"] for r in rep}["depth"] == "no file"


def test_end_to_end_into_the_database(results, tmp_path):
    client = TestClient(create_app(db_path=tmp_path / "runs.db"))
    post = lambda url, payload: client.post("/runs/pinn", json=payload).json()
    assert "not sent" in submit(results, post=post)[0]["result"]          # 3 steps = smoke: refused by default
    rep = submit(results, allow_smoke=True, post=post)
    run_id = rep[0]["id"]
    stored = client.get(f"/runs/pinn/{run_id}").json()
    assert stored["case"] == "plate_partial_2d" and stored["metrics"]["variant"] == "band"
    assert stored["metrics"]["status"] == "smoke" and stored["provenance"] == "unverified_user_submission"
    assert any(r["id"] == run_id for r in client.get("/runs/pinn").json()["runs"])
