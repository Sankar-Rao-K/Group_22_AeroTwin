import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from api.main import create_app


def payload(case="rod_1d", **extra):
    return {"metrics":{"case":case,"seed":2026,"adam_steps":5,"rmse_K":5.,
        "mae_K":4.,"max_abs_K":10.,"rel_l2_rise":.1, **extra},
        "history":[{"step":1,"total":2.}]}


class RunListingTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = Path(tmp.name)/"runs.db"
        self.client = TestClient(create_app(db_path=self.db))
        self.addCleanup(self.client.close)

    def add(self, **kwargs):
        r = self.client.post("/runs/pinn",json=payload(**kwargs))
        self.assertEqual(r.status_code,201,r.text)
        return r.json()["id"]

    def test_summary_and_detail(self):
        ident = self.add(case="plate_partial_2d", variant="hard",status="smoke",
                         warmed_rmse_K=7., aligned={"away_rmse_K":3.,"near_max_abs_K":20.})
        row = self.client.get("/runs/pinn").json()["runs"][0]
        self.assertEqual(row["id"],ident)
        self.assertEqual(row["summary"],{"variant":"hard","status":"smoke","seed":2026,
            "adam_steps":5,"rmse_K":5.,"mae_K":4.,"max_abs_K":10.,"warmed_rmse_K":7.,
            "aligned_away_rmse_K":3.,"aligned_near_max_abs_K":20.})
        self.assertEqual(row["provenance"],"unverified_user_submission")
        self.assertNotIn("history",row)
        self.assertIn("history",self.client.get(f"/runs/pinn/{ident}").json())

    def test_case_filter_before_limit(self):
        first = self.add(case="plate_partial_2d")
        second = self.add(case="plate_partial_2d")
        latest = self.add()
        self.assertEqual([r["id"] for r in self.client.get("/runs/pinn?limit=1").json()["runs"]],[latest])
        self.assertEqual([r["id"] for r in self.client.get("/runs/pinn?case=plate_partial_2d&limit=1").json()["runs"]],[second])
        self.assertEqual([r["id"] for r in self.client.get("/runs/pinn?case=plate_partial_2d").json()["runs"]],[second,first])
        self.assertEqual(self.client.get("/runs/pinn?case=plate_default_2d").json()["runs"],[])

    def test_missing_and_malformed_optional_fields(self):
        self.add(aligned="invalid",warmed_rmse_K=-2,status={"invalid":True})
        summary = self.client.get("/runs/pinn").json()["runs"][0]["summary"]
        for key in ("aligned_away_rmse_K","aligned_near_max_abs_K","warmed_rmse_K","status","variant"):
            self.assertIsNone(summary[key])

    def test_validation_and_reopen(self):
        ident = self.add()
        for path in ("/runs/pinn?case=bad","/runs/pinn?limit=0","/runs/pinn?limit=201"):
            self.assertEqual(self.client.get(path).status_code,422)
        with TestClient(create_app(db_path=self.db)) as other:
            self.assertEqual(other.get("/runs/pinn").json()["runs"][0]["id"],ident)
