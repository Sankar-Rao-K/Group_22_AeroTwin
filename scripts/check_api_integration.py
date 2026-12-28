"""Exercise FastAPI + solver + SQLite with isolated synthetic submissions."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
import numpy as np
from fastapi.testclient import TestClient
from api.main import create_app
from src.physics.config import load_config
from src.solver.solver_1d import solve_1d


def run():
    checks = []
    def check(name, condition):
        checks.append({"check":name,"passed":bool(condition)})
    config = load_config()
    duration = config["simulation"]["duration"]
    with tempfile.TemporaryDirectory() as tmp:
        db = Path(tmp)/"run.db"
        with TestClient(create_app(db_path=db)) as client:
            check("health",client.get("/health").json()["status"]=="ok")
            conf = client.get("/reference/config").json()
            check("configuration fingerprint",conf["config_sha256"]==
                  hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest())
            rod = client.get("/reference/rod/profile").json()
            x,t,H = solve_1d(config,51,.1)
            check("rod reference",rod["shape"]==[51] and np.allclose(rod["temperature_K"],H[-1]))
            plate = client.get("/reference/plate/field").json()
            check("legacy plate",plate["shape"]==[26,51] and plate["grid_policy"]=="legacy")
            aligned = client.get("/reference/plate/field?resolution=aligned").json()
            check("aligned plate",aligned["grid_policy"]=="aligned" and aligned["dx_m"]<=.001000001
                  and np.isfinite(aligned["temperature_K"]).all())
            check("invalid reference query",client.get(f"/reference/rod/profile?t={duration+1}").status_code==422)
            check("dashboard CORS",client.get("/health",headers={"Origin":"http://localhost:5173"}).headers.get("access-control-allow-origin")=="http://localhost:5173")
            check("empty registry",client.get("/runs/pinn").json()=={"runs":[]})
            def fixture(case):
                return {"metrics":{"case":case,"seed":2026,"adam_steps":1,"status":"smoke",
                          "variant":"integration_fixture","mae_K":2.,"rmse_K":3.,"max_abs_K":4.,
                          "rel_l2_rise":.1,"aligned":{"away_rmse_K":2.,"near_max_abs_K":4.}},
                        "history":[{"step":1,"total":1.}]}
            a = client.post("/runs/pinn",json=fixture("plate_partial_2d"))
            b = client.post("/runs/pinn",json=fixture("rod_1d"))
            check("submit synthetic fixtures",a.status_code==b.status_code==201)
            aid = a.json()["id"]
            rows = client.get("/runs/pinn").json()["runs"]
            check("compact summaries",len(rows)==2 and rows[-1]["summary"]["aligned_away_rmse_K"]==2.
                  and all(r["provenance"]=="unverified_user_submission" and "history" not in r for r in rows))
            filtered = client.get("/runs/pinn?case=plate_partial_2d&limit=1").json()["runs"]
            check("filter before limit",len(filtered)==1 and filtered[0]["id"]==aid)
            check("run detail",client.get(f"/runs/pinn/{aid}").json()["metrics"]==fixture("plate_partial_2d")["metrics"])
            with TestClient(create_app(db_path=db)) as reopened:
                check("SQLite persistence",reopened.get(f"/runs/pinn/{aid}").json()==a.json())
            check("invalid submission, filter and unknown run",client.post("/runs/pinn",json={}).status_code==422
                  and client.get("/runs/pinn?case=wrong").status_code==422
                  and client.get("/runs/pinn/99999").status_code==404)
    return {"provenance":"isolated synthetic API fixtures; not real training or browser e2e",
            "passed":sum(c["passed"] for c in checks),"total":len(checks),"checks":checks}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=Path("Day 13/api_integration_diagnostics.json"))
    args=parser.parse_args()
    result=run()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2)+"\n")
    print(f"{result['passed']}/{result['total']} checks passed")
    raise SystemExit(0 if result["passed"]==result["total"] else 1)
