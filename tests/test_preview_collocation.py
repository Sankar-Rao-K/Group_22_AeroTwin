import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

from scripts.preview_collocation import preview
from src.geometry.naca import half_thickness, parse_code
from src.physics.config import load_blade_spec, load_config


class PreviewTests(unittest.TestCase):
    def test_reproducibility_and_shape(self):
        for case, dim in [("rod", 2),("plate", 3),("blade", 4)]:
            with self.subTest(case=case):
                a, A = preview(case, 500, 2026)
                b, B = preview(case, 500, 2026)
                c, _ = preview(case, 500, 2027)
                self.assertEqual(a,b)
                self.assertNotEqual(a["batch_sha256"],c["batch_sha256"])
                self.assertEqual(A["pde"].shape,(500,dim))
                for k in A:
                    np.testing.assert_array_equal(A[k],B[k])
                self.assertGreaterEqual(a["pde_fraction_in_front"],.48)
                self.assertFalse(a["training_run"])

    def test_plate_boundaries(self):
        _, arrays = preview("plate",600)
        cfg = load_config()
        X = arrays["dirichlet_points"]
        hot = X[:,0] == 0
        lo = cfg["boundaries"]["plate_partial"]["heated_y_min_m"]
        hi = cfg["boundaries"]["plate_partial"]["heated_y_max_m"]
        self.assertTrue(np.all((X[hot,1]>=lo)&(X[hot,1]<=hi)))
        np.testing.assert_allclose(arrays["dirichlet_theta"][hot],np.clip(X[hot,-1]/cfg["conditions"]["heating_ramp_seconds"],0,1))
        self.assertTrue(np.all(arrays["dirichlet_theta"][~hot]==0))
        np.testing.assert_allclose(np.linalg.norm(arrays["neumann_normals"],axis=1),1)

    def test_blade_geometry(self):
        _, a = preview("blade",600)
        spec = load_blade_spec()
        x,y,z,_ = a["pde"].T
        self.assertTrue(np.all(np.abs(y)<=half_thickness(x,spec["chord"],parse_code(spec["profile"]))+1e-12))
        self.assertTrue(np.all((z>=0)&(z<=spec["span"])))

    def test_optional_write(self):
        root = Path(__file__).resolve().parents[1]
        env = dict(os.environ,PYTHONPATH=str(root))
        with tempfile.TemporaryDirectory() as d:
            cmd = [sys.executable,"-m","scripts.preview_collocation","--case","plate","--count","100"]
            result = subprocess.run(cmd,cwd=d,env=env,capture_output=True,text=True,check=True)
            self.assertFalse(list(Path(d).iterdir()))
            out = Path(d)/"batch.npz"
            subprocess.run(cmd+["--output",str(out)],cwd=d,env=env,capture_output=True,check=True)
            with np.load(out,allow_pickle=False) as f:
                self.assertEqual(f["pde"].shape,(100,3))
                self.assertEqual(json.loads(f["metadata_json"].item())["batch_sha256"],json.loads(result.stdout)["batch_sha256"])

    def test_invalid_parameters(self):
        for count,seed in [(0,2026),(100,-1)]:
            with self.assertRaises(ValueError):
                preview("rod",count,seed)
