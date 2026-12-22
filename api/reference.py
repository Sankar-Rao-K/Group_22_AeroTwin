"""Cached, configuration-driven numerical reference fields for the local API."""
from functools import lru_cache
import hashlib
import json
import numpy as np

from src.physics.config import load_config
from src.solver.solver_1d import solve_1d, thermal_diffusivity
from src.solver.solver_2d import solve_2d
from src.solver.plate_refinement import solve_aligned_plate


class ReferenceService:
    def __init__(self, config=None):
        self.config = load_config() if config is None else config
        self.duration = float(self.config["simulation"]["duration"])
        self.alpha = thermal_diffusivity(self.config)
        self.config_hash = hashlib.sha256(json.dumps(self.config,sort_keys=True).encode()).hexdigest()

    @lru_cache(maxsize=4)
    def rod(self):
        return solve_1d(self.config,nx=51,requested_dt=.1)

    @lru_cache(maxsize=4)
    def plate(self, case, resolution="legacy"):
        if case not in {"partial","default"}:
            raise ValueError("case must be partial or default")
        if resolution == "aligned":
            if case != "partial":
                raise ValueError("aligned resolution is only defined for partial heating")
            return solve_aligned_plate(self.config)
        if resolution != "legacy":
            raise ValueError("resolution must be legacy or aligned")
        return solve_2d(self.config,51,26,.1,partial=self.config["boundaries"]["plate_partial"] if case=="partial" else None)

    def _at_time(self,t,times,field):
        if not np.isfinite(t) or not 0 <= t <= self.duration:
            raise ValueError(f"time must be within 0 to {self.duration} seconds")
        i = int(np.searchsorted(times,t,side="left"))
        if i==0 or times[i]==t:
            return field[i], [float(times[i]),float(times[i])]
        w = float((t-times[i-1])/(times[i]-times[i-1]))
        return (1-w)*field[i-1]+w*field[i], [float(times[i-1]),float(times[i])]

    def _base(self,t,bracket):
        return {"time_s":float(t),"interpolation_bracket_s":bracket,
                "source":"finite_difference_reference","is_3d_blade_solution":False,
                "alpha_m2_s":self.alpha,"config_sha256":self.config_hash}

    def rod_profile(self,t):
        x,times,H = self.rod()
        values,b = self._at_time(t,times,H)
        return {**self._base(t,b),"case":"rod_1d","x_m":x.tolist(),
                "temperature_K":values.tolist(),"shape":[len(x)]}

    def plate_field(self,t,case,resolution="legacy"):
        x,y,times,H = self.plate(case,resolution)
        values,b = self._at_time(t,times,H)
        return {**self._base(t,b),"case":f"plate_{case}_2d","x_m":x.tolist(),"y_m":y.tolist(),
                "temperature_K":values.tolist(),"shape":[len(y),len(x)],
                "array_order":["y","x"],"grid_policy":resolution,
                "dx_m":float(x[1]-x[0]),"dy_m":float(y[1]-y[0]),
                "dt_s":float(times[1]-times[0]),
                "reference_status":"aligned_candidate_review_required" if resolution=="aligned" else "legacy_compatibility"}
