import tempfile
import unittest
from pathlib import Path
import numpy as np
from scripts.validate_pinn_reference import run, ColdBaseline
from src.physics.config import load_config
from src.pinn.evaluation import error_metrics, evaluate_rod, evaluate_plate
from src.solver.solver_1d import solve_1d


class ReferenceEvaluationTests(unittest.TestCase):
    def test_error_formulas(self):
        m = error_metrics([301,304],[300,302])
        self.assertAlmostEqual(m["mae_K"],1.5)
        self.assertAlmostEqual(m["rmse_K"],np.sqrt(2.5))
        self.assertAlmostEqual(m["max_abs_K"],2)
        self.assertAlmostEqual(m["rel_l2_rise"],np.sqrt(5)/2)

    def test_undefined_relative_l2(self):
        self.assertIsNone(error_metrics([300],[300])["rel_l2_rise"])

    def test_rod_oracle_and_cold(self):
        r = run("rod")
        self.assertLess(r["exact_reference_oracle"]["max_abs_K"],1e-9)
        self.assertAlmostEqual(r["cold_baseline"]["max_abs_K"],500)
        self.assertFalse(r["training_run"])

    def test_plate_oracle_and_cold(self):
        r = run("plate")
        a,b = r["exact_reference_oracle"],r["cold_baseline"]
        self.assertEqual(a["shape"],[101,26,51])
        self.assertLess(a["max_abs_K"],1e-9)
        self.assertGreater(b["warmed_rmse_K"],2*b["rmse_K"])

    def test_incorrect_predictions(self):
        class Bad:
            def predict(self,X): return np.full((len(X),2),300)
        class Nan:
            def predict(self,X): return np.full(len(X),np.nan)
        for model in [Bad(),Nan()]:
            with self.assertRaises(ValueError):
                evaluate_rod(model,load_config())

    def test_whole_edge(self):
        cfg=load_config()
        out=evaluate_plate(ColdBaseline(300),cfg,partial={})
        self.assertEqual(out["metrics"]["case"],"plate_default_2d")
        np.testing.assert_allclose(out["reference_K"][-1,:,0],800)

    def test_input_grid_mismatch(self):
        x,t,H=solve_1d(load_config(),101,.1)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"prediction.npz"
            np.savez(p,x_m=x,time_s=t,prediction_K=H+2)
            self.assertAlmostEqual(run("rod",p)["metrics"]["rmse_K"],2)
            np.savez(p,x_m=x[::-1],time_s=t,prediction_K=H)
            with self.assertRaises(ValueError):
                run("rod",p)
