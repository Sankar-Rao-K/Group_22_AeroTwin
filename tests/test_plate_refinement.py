"""Day 11 alignment, streaming and API compatibility checks."""
import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from fastapi.testclient import TestClient

from api.main import create_app
from scripts.export_aligned_plate import export
from src.physics.config import load_config
from src.solver.plate_refinement import (
    aligned_plate_counts, refinement_study, solve_aligned_plate,
    solve_partial_snapshots,
)
from src.solver.solver_2d import heated_mask, solve_2d


class PlateRefinementTests(unittest.TestCase):
    def setUp(self):
        self.config=load_config()
        self.partial=self.config["boundaries"]["plate_partial"]

    def test_aligned_grid(self):
        nx,ny=aligned_plate_counts(self.config)
        self.assertEqual((nx,ny),(101,51))
        x,y,t,H=solve_aligned_plate(self.config)
        mask=heated_mask(y,self.partial)
        np.testing.assert_allclose(y[mask][[0,-1]],[.015,.035],atol=1e-12)
        self.assertEqual(H.shape,(401,51,101))
        self.assertTrue(np.isfinite(H).all())
        self.assertTrue(np.all(H>=300-1e-8) and np.all(H<=800+1e-8))
        np.testing.assert_allclose(H,H[:,::-1,:],atol=1e-8)

    def test_alignment_uses_config_not_fixed_counts(self):
        c=copy.deepcopy(self.config)
        c["boundaries"]["plate_partial"]["heated_y_min_m"]=.0125
        c["boundaries"]["plate_partial"]["heated_y_max_m"]=.0375
        nx,ny=aligned_plate_counts(c)
        self.assertEqual((nx,ny),(101,53))
        y=np.linspace(0,.05,ny)
        for v in [.0125,.0375]:
            self.assertLess(np.min(np.abs(y-v)),1e-12)

    def test_alignment_rejects_unrepresentable_endpoints(self):
        c=copy.deepcopy(self.config)
        c["boundaries"]["plate_partial"]["heated_y_min_m"]=.01*np.sqrt(2)
        with self.assertRaisesRegex(ValueError,"cannot align"):
            aligned_plate_counts(c)

    def test_streaming_matches_full_history_on_and_off_grid(self):
        x,y,t,H=solve_2d(self.config,51,26,.1,partial=self.partial)
        a,b,s,S,m=solve_partial_snapshots(self.config,51,26,.1,[0,.15,1.,10.])
        np.testing.assert_array_equal(a,x)
        np.testing.assert_array_equal(b,y)
        np.testing.assert_allclose(S[0],H[0],atol=1e-10)
        np.testing.assert_allclose(S[1],.5*(H[1]+H[2]),atol=1e-10)
        np.testing.assert_allclose(S[2],H[10],atol=1e-10)
        np.testing.assert_allclose(S[3],H[-1],atol=1e-10)
        self.assertFalse(m["boundary_aligned"])
        self.assertLessEqual(m["diffusion_number_sum"],.45+1e-12)

    def test_invalid_samples_and_work_limit(self):
        for times in ([2,1],[0,0],[0,11],[float("nan")],[]):
            with self.assertRaises(ValueError):
                solve_partial_snapshots(self.config,51,26,.1,times)
        with self.assertRaisesRegex(ValueError,"work limit"):
            solve_partial_snapshots(self.config,1001,501,.001,[10])

    def test_refinement_reports_boundary_and_actual_errors(self):
        data=refinement_study(self.config,levels=2,sample_times=[1.,2.,5.,10.])
        old=data["legacy_vs_aligned"]
        aligned=data["aligned_comparisons"][0]
        self.assertFalse(old["coarse"]["boundary_aligned"])
        self.assertTrue(all(g["boundary_aligned"] for g in data["levels"]))
        self.assertGreater(old["all"]["max_abs_K"],50)
        self.assertLess(aligned["all"]["rmse_K"],old["all"]["rmse_K"])
        self.assertLess(aligned["away_from_junction"]["max_abs_K"],aligned["all"]["max_abs_K"])
        self.assertIn("not exact-solution error",data["method"])

    def test_snapshot_export_provenance(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"reference.npz"
            r=export(self.config,path,spacing_m=.001,dt=.025,times=[0,2,10])
            self.assertFalse(r["full_time_history"])
            self.assertEqual(r["shape"],[3,51,101])
            self.assertEqual(r["file_sha256"],hashlib.sha256(path.read_bytes()).hexdigest())
            self.assertEqual(json.loads(path.with_suffix(".json").read_text()),r)
            with np.load(path,allow_pickle=False) as z:
                self.assertEqual(set(z.files),{"x_m","y_m","time_s","temperature_K"})
                np.testing.assert_array_equal(z["time_s"],[0,2,10])
                np.testing.assert_allclose(z["temperature_K"][0],300)

    def test_legacy_and_aligned_api_contract(self):
        with tempfile.TemporaryDirectory() as d, TestClient(create_app(db_path=Path(d)/"test.db")) as c:
            legacy=c.get("/reference/plate/field?t=2")
            self.assertEqual(legacy.status_code,200)
            self.assertEqual(legacy.json()["shape"],[26,51])
            self.assertEqual(legacy.json()["grid_policy"],"legacy")
            aligned=c.get("/reference/plate/field?t=2&resolution=aligned")
            self.assertEqual(aligned.status_code,200,aligned.text[:300])
            r=aligned.json()
            self.assertEqual(r["shape"],[51,101])
            self.assertEqual(r["reference_status"],"aligned_candidate_review_required")
            self.assertAlmostEqual(r["dy_m"],.001)
            x,y,t,H=solve_aligned_plate(self.config)
            np.testing.assert_allclose(r["temperature_K"],H[80])
            self.assertEqual(c.get("/reference/plate/field?case=default&resolution=aligned").status_code,422)
            self.assertEqual(c.get("/reference/plate/field?resolution=invalid").status_code,422)
