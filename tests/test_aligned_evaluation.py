import unittest
import numpy as np
from src.physics.config import load_config
from src.pinn.evaluation import evaluate_plate_aligned, junction_distance
from src.solver.plate_refinement import aligned_plate_counts, solve_partial_snapshots
from scripts.validate_aligned_evaluation import FieldModel


class AlignedEvaluationTests(unittest.TestCase):
    def setUp(self):
        self.config = load_config()
        self.config["simulation"]["duration"] = .2
        self.options = dict(max_spacing_m=.005, requested_dt=.05, sample_times=[.1,.2])
        nx, ny = aligned_plate_counts(self.config, .005)
        self.oracle = FieldModel(solve_partial_snapshots(self.config,nx,ny,.05,[.1,.2]))

    def score(self, model=None, **kwargs):
        return evaluate_plate_aligned(model or self.oracle,self.config,**(self.options | kwargs))

    def test_oracle(self):
        self.assertLess(self.score()["metrics"]["max_abs_K"],1e-9)

    def test_junction_distance(self):
        p = self.config["boundaries"]["plate_partial"]
        np.testing.assert_allclose(junction_distance([0,.005,0],
            [p["heated_y_min_m"],p["heated_y_min_m"],p["heated_y_max_m"]],self.config),[0,.005,0])

    def test_partition(self):
        m = self.score()["metrics"]
        self.assertAlmostEqual(m["near_node_fraction"]+m["away_node_fraction"],1)
        self.assertEqual(m["near_sample_count"]+m["away_sample_count"],np.prod(m["shape"]))
        self.assertTrue(m["boundary_aligned"])

    def test_empty_region(self):
        self.assertIsNone(self.score(exclusion_m=0)["metrics"]["near_rmse_K"])
        self.assertIsNone(self.score(exclusion_m=1)["metrics"]["away_rmse_K"])

    def test_constant_offset(self):
        oracle = self.oracle
        class Offset:
            def predict(self, points):
                return oracle.predict(points)+3
        m = self.score(Offset())["metrics"]
        for key in ("rmse_K","near_rmse_K","away_rmse_K","max_abs_K"):
            self.assertAlmostEqual(m[key],3)

    def test_single_snapshot_metadata(self):
        m = self.score(sample_times=[.2])["metrics"]
        self.assertEqual(m["nt"],1)
        self.assertEqual(m["sample_times_s"],[.2])
        self.assertGreater(m["dt_s"],0)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            self.score(exclusion_m=-1)
        with self.assertRaises(ValueError):
            self.score(sample_times=[.2,.1])
        class Invalid:
            def predict(self, points):
                return np.full(len(points),np.nan)
        with self.assertRaises(ValueError):
            self.score(Invalid())
