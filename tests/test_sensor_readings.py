import copy
import unittest
import numpy as np
from src.physics.config import load_config
from src.sensors.readings import COLUMNS, bilinear_samples, generate_readings, layout_points


class SensorReadingsTests(unittest.TestCase):
    def setUp(self):
        self.config = load_config()
        self.config["simulation"]["duration"] = .025
        self.layout = {"plate_case":"partial","first_sample_s":.01,
            "sample_interval_s":.01,"noise_std_K":1.,
            "sensors":[{"id":"A","x_mm":2,"y_mm":25},{"id":"B","x_mm":5,"y_mm":30}]}

    def test_layout_units_and_sampling(self):
        ids,pts,t = layout_points(self.layout,self.config)
        self.assertEqual(ids,["A","B"])
        np.testing.assert_allclose(pts,[[.002,.025],[.005,.030]])
        np.testing.assert_allclose(t,[.01,.02])

    def test_bilinear_linear_field_and_endpoints(self):
        x,y=np.array([0.,1.,2.]),np.array([0.,1.])
        X,Y=np.meshgrid(x,y)
        field=5+2*X+3*Y
        pts=[[.25,.75],[2,1],[0,0]]
        np.testing.assert_allclose(bilinear_samples(x,y,[field,field+10],pts),
                                   [[7.75,12.,5.],[17.75,22.,15.]])
        with self.assertRaises(ValueError):
            bilinear_samples(x,y,[field],[[3,1]])

    def test_zero_noise_and_reference(self):
        rows,m=generate_readings(self.config,self.layout,noise_std_K=0,check=True)
        self.assertEqual(len(rows),4)
        self.assertEqual(tuple(rows[0]),COLUMNS)
        self.assertTrue(all(r["T_K"]==r["T_clean_K"] for r in rows))
        self.assertTrue(m["reference_grid"]["boundary_aligned"])
        self.assertLessEqual(m["reference_grid"]["dx_m"],.00025)
        self.assertEqual(len(m["grid_discrepancies"]),3)

    def test_seed_and_no_mutation(self):
        snapshot=copy.deepcopy(self.layout)
        a,m=generate_readings(self.config,self.layout,seed=42)
        b,_=generate_readings(self.config,self.layout,seed=42)
        c,_=generate_readings(self.config,self.layout,seed=43)
        self.assertEqual(a,b)
        self.assertNotEqual(a,c)
        self.assertEqual(self.layout,snapshot)
        self.assertEqual(m["seed"],42)
        self.assertEqual(m["noise_std_K"],1.)

    def test_reject_bad_layout(self):
        for key,value in (("plate_case","default"),("sample_interval_s",0),
                           ("first_sample_s",0),("first_sample_s",.1)):
            layout=self.layout|{key:value}
            with self.assertRaises(ValueError):
                layout_points(layout,self.config)
        for sensors in ([{"id":"X","x_mm":101,"y_mm":0}],
                        [self.layout["sensors"][0]]*2):
            with self.assertRaises(ValueError):
                layout_points(self.layout|{"sensors":sensors},self.config)

    def test_invalid_noise_and_seed(self):
        for opts in ({"noise_std_K":-1},{"noise_std_K":float("nan")},{"seed":-1}):
            with self.assertRaises(ValueError):
                generate_readings(self.config,self.layout,**opts)
