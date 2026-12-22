"""PINN problem definitions: where the PDE, boundary and initial conditions apply.

Each problem draws fresh training points on request (owners: Pavan for the losses,
Ritika for the point sets; Day 10 fixes by Ritika: blade thickness read from the
profile code, blade sampling imported only when the blade case is used). Batches are dicts of numpy arrays:
  "pde":       (N, d) interior points (x..., t)
  "dirichlet": ((N, d) points, (N,) target theta)
  "neumann":   ((N, d) points, (N, d-1) outward normals): n . grad(theta) = 0
The initial condition T = T0 is built into the network (hard_ic), so it needs no points.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ..geometry.naca import parse_code
from ..physics.derived import alpha as alpha_of, ramp


@dataclass
class Sizes:
    pde: int = 2000
    boundary: int = 400


class Problem:
    name = "problem"
    spatial_dims = 1

    def __init__(self, config: dict, sizes: Sizes | None = None):
        self.config = config
        self.sizes = sizes or Sizes()
        c = config["conditions"]
        self.t0 = float(c["initial_temperature"])
        self.dT = float(c["hot_boundary_temperature"]) - self.t0
        self.ramp_s = float(c["heating_ramp_seconds"])
        self.duration = float(config["simulation"]["duration"])
        self.alpha = alpha_of(config)
        self.length_scale = float(np.sqrt(self.alpha * self.duration))  # for Neumann residual scaling

    @property
    def lower(self):
        raise NotImplementedError

    @property
    def upper(self):
        raise NotImplementedError

    def batch(self, rng: np.random.Generator) -> dict:
        raise NotImplementedError

    def _times(self, n, rng):
        # half uniform, half packed into the first 2 s where the ramp and steep fronts are
        return np.concatenate((rng.uniform(0, self.duration, n - n // 2),
                               rng.uniform(0, 1, n // 2) ** 2 * min(self.duration, 2.0 * self.ramp_s)))


class Rod1D(Problem):
    name = "rod_1d"
    spatial_dims = 1

    @property
    def lower(self):
        return [0.0, 0.0]

    @property
    def upper(self):
        return [float(self.config["geometry"]["length"]), self.duration]

    def batch(self, rng):
        L = self.upper[0]
        n, nb = self.sizes.pde, self.sizes.boundary
        band = min(L, 4 * self.length_scale)
        x = np.concatenate((rng.uniform(0, L, n // 2), band * rng.uniform(0, 1, n - n // 2) ** 1.5))
        pde = np.column_stack((x, self._times(n, rng)))
        tl = self._times(nb, rng)
        left = np.column_stack((np.zeros(nb), tl))
        right = np.column_stack((np.full(nb // 4, L), rng.uniform(0, self.duration, nb // 4)))
        X = np.vstack((left, right))
        target = np.concatenate((ramp(tl, self.ramp_s), np.zeros(len(right))))
        return {"pde": pde, "dirichlet": (X, target)}


class PlatePartial2D(Problem):
    """Plate with only part of the x = 0 edge heated (true 2D case)."""
    name = "plate_partial_2d"
    spatial_dims = 2

    @property
    def lower(self):
        return [0.0, 0.0, 0.0]

    @property
    def upper(self):
        g = self.config["geometry"]
        return [float(g["length"]), float(g["width"]), self.duration]

    def batch(self, rng):
        L, W, _ = self.upper
        p = self.config["boundaries"]["plate_partial"]
        y0, y1 = float(p["heated_y_min_m"]), float(p["heated_y_max_m"])
        n, nb = self.sizes.pde, self.sizes.boundary
        band = min(L, 4 * self.length_scale)
        nf = n // 2
        x = np.concatenate((rng.uniform(0, L, n - nf), band * rng.uniform(0, 1, nf) ** 1.5))
        y = np.concatenate((rng.uniform(0, W, n - nf), rng.uniform(max(0, y0 - band), min(W, y1 + band), nf)))
        pde = np.column_stack((x, y, self._times(n, rng)))

        th = self._times(nb, rng)
        hot = np.column_stack((np.zeros(nb), rng.uniform(y0, y1, nb), th))
        nr = nb // 4
        right = np.column_stack((np.full(nr, L), rng.uniform(0, W, nr), rng.uniform(0, self.duration, nr)))
        dir_X = np.vstack((hot, right))
        dir_target = np.concatenate((ramp(th, self.ramp_s), np.zeros(nr)))

        # insulated: rest of x = 0 edge (normal -x), y = 0 (normal -y), y = W (normal +y)
        ni = nb
        yl = np.concatenate((rng.uniform(0, y0, ni // 2), rng.uniform(y1, W, ni - ni // 2)))
        left_ins = np.column_stack((np.zeros(ni), yl, self._times(ni, rng)))
        xb = np.concatenate((rng.uniform(0, L, ni // 2), band * rng.uniform(0, 1, ni - ni // 2)))
        tb = self._times(ni, rng)
        side = rng.uniform(0, 1, ni) < 0.5
        bottom_top = np.column_stack((xb, np.where(side, 0.0, W), tb))
        neu_X = np.vstack((left_ins, bottom_top))
        normals = np.vstack((np.tile([-1.0, 0.0], (ni, 1)),
                             np.column_stack((np.zeros(ni), np.where(side, -1.0, 1.0)))))
        return {"pde": pde, "dirichlet": (dir_X, dir_target), "neumann": (neu_X, normals)}


class Blade3D(Problem):
    """NACA blade: leading-edge surface heated with a spanwise profile, other faces insulated."""
    name = "blade_3d"
    spatial_dims = 3

    def __init__(self, config: dict, spec: dict, sizes: Sizes | None = None):
        super().__init__(config, sizes)
        self.spec = spec
        self.chord, self.span = float(spec["chord"]), float(spec["span"])
        # blade_spec.json gives the profile code ("NACA 0012"), not a thickness ratio
        self.half_t = 0.501 * parse_code(spec["profile"]) * self.chord  # conservative envelope of the NACA curve
        self.hot_x = float(config["boundaries"]["blade"]["hot_x_over_chord"]) * self.chord

    @property
    def lower(self):
        return [0.0, -self.half_t, 0.0, 0.0]

    @property
    def upper(self):
        return [self.chord, self.half_t, self.span, self.duration]

    def batch(self, rng):
        from ..geometry import sampling   # Shankar's blade sampler; only the blade case needs it
        n, nb = self.sizes.pde, self.sizes.boundary
        xyz = sampling.blade_interior(self.spec, n, rng, le_fraction=0.5)
        pde = np.column_stack((xyz, self._times(n, rng)))

        hot_pts, _ = sampling.blade_side_surface(self.spec, nb, rng, (0.0, self.hot_x))
        th = self._times(nb, rng)
        target = ramp(th, self.ramp_s)  # uniform spanwise hot-edge profile in the current config
        dir_X = np.column_stack((hot_pts, th))

        ins_pts, ins_n = sampling.blade_side_surface(self.spec, nb, rng, (self.hot_x, self.chord))
        cap_pts, cap_n = sampling.blade_caps(self.spec, nb // 2, rng)
        neu_pts = np.vstack((ins_pts, cap_pts))
        neu_X = np.column_stack((neu_pts, self._times(len(neu_pts), rng)))
        return {"pde": pde, "dirichlet": (dir_X, target), "neumann": (neu_X, np.vstack((ins_n, cap_n)))}
