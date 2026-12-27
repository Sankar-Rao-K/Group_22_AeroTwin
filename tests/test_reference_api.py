import copy
import tempfile
import unittest
from pathlib import Path

import numpy as np
from fastapi.testclient import TestClient

from api.main import create_app
from src.physics.config import load_config
from src.solver.solver_1d import solve_1d
from src.solver.solver_2d import solve_2d


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db=Path(self.tmp.name)/"runs.db"
        self.client=TestClient(create_app(db_path=self.db))
        self.addCleanup(self.client.close)

    def test_health_config_no_database(self):
        self.assertEqual(self.client.get("/health").status_code,200)
        info=self.client.get("/reference/config").json()
        self.assertAlmostEqual(info["alpha_m2_s"],11.4/(8190*435))
        self.assertFalse(self.db.exists())

    def test_rod_grid_exact(self):
        x,t,H=solve_1d(load_config(),51,.1)
        r=self.client.get("/reference/rod/profile",params={"t":10}).json()
        np.testing.assert_allclose(r["x_m"],x)
        np.testing.assert_allclose(r["temperature_K"],H[-1])
        self.assertFalse(r["is_3d_blade_solution"])

    def test_rod_interpolation(self):
        _,_,H=solve_1d(load_config(),51,.1)
        data=self.client.get("/reference/rod/profile?t=0.15").json()
        np.testing.assert_allclose(data["temperature_K"],(H[1]+H[2])/2)
        self.assertEqual(data["time_s"],.15)

    def test_plate_field(self):
        c=load_config();x,y,t,H=solve_2d(c,51,26,.1,partial=c["boundaries"]["plate_partial"])
        r=self.client.get("/reference/plate/field?t=10").json()
        self.assertEqual(r["shape"],[26,51])
        np.testing.assert_allclose(r["temperature_K"],H[-1])
        self.assertEqual(r["array_order"],["y","x"])
        d=self.client.get("/reference/plate/field?t=10&case=default").json()
        np.testing.assert_allclose(np.array(d["temperature_K"])[:,0],800)

    def test_invalid_time_or_case(self):
        for path in ["/reference/rod/profile?t=-1","/reference/rod/profile?t=11",
                     "/reference/rod/profile?t=nan","/reference/plate/field?case=blade"]:
            self.assertEqual(self.client.get(path).status_code,422)

    def payload(self):
        return {"metrics":{"case":"rod_1d_day9","seed":2026,"adam_steps":500,
            "mae_K":4.0,"rmse_K":5.0,"max_abs_K":10.0,"rel_l2_rise":.1},
                "history":[{"step":1,"total":2.0},{"step":500,"total":.5}]}

    def test_store_and_reopen(self):
        p=self.payload()
        p["provenance"]="verified"  # caller cannot override server provenance
        r=self.client.post("/runs/pinn",json=p)
        self.assertEqual(r.status_code,201,r.text)
        item=r.json()
        self.assertEqual(item["provenance"],"unverified_user_submission")
        self.assertEqual(item["metrics"],p["metrics"])
        with TestClient(create_app(db_path=self.db)) as other:
            self.assertEqual(other.get(f"/runs/pinn/{item['id']}").json(),item)
            self.assertEqual(len(other.get("/runs/pinn").json()["runs"]),1)

    def test_reject_bad_runs(self):
        invalid=[{},self.payload(),self.payload()]
        invalid[1]["metrics"]["rmse_K"]=-1
        invalid[2]["history"][1]["step"]=1
        for p in invalid:
            self.assertEqual(self.client.post("/runs/pinn",json=p).status_code,422)
        self.assertEqual(self.client.get("/runs/pinn/123").status_code,404)
        self.assertEqual(self.client.get("/runs/pinn").json()["runs"],[])

    def test_dashboard_cors(self):
        r=self.client.get("/reference/rod/profile?t=2",headers={"Origin":"http://localhost:5173"})
        self.assertEqual(r.headers.get("access-control-allow-origin"),"http://localhost:5173")
