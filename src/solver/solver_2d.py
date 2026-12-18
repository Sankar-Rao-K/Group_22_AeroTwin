"""2D explicit FTCS with reflected ghost nodes on insulated boundaries."""
import math
import numpy as np
from .stability import stable_dt
from .solver_1d import thermal_diffusivity, hot_boundary


def plate_time_grid(config, nx, ny, requested_dt, *, grid_api=None):
    if any(not isinstance(n, int) or isinstance(n, bool) or n < 3 for n in (nx, ny)):
        raise ValueError('At least three nodes per axis required')
    if grid_api is None:
        from src.geometry import grids as grid_api
    x, y = grid_api.plate_grid(config, nx, ny)
    dx, dy = x[1]-x[0], y[1]-y[0]
    alpha = thermal_diffusivity(config)
    cap = stable_dt(requested_dt, alpha, dx, dy)
    duration = config['simulation']['duration']
    if math.ceil(duration/cap+1)*nx*ny > 10_000_000:
        raise ValueError('Temperature history exceeds prototype memory limit')
    t = grid_api.time_levels(duration, cap)
    dt = t[1]-t[0]
    return x, y, t, alpha*dt/dx**2, alpha*dt/dy**2


def heated_mask(y, partial=None):
    """None means full left-edge heating; otherwise explicit physical limits in metres."""
    if partial is None:
        return np.ones(len(y), dtype=bool)
    lo, hi = partial['heated_y_min_m'], partial['heated_y_max_m']
    if not (math.isfinite(lo) and math.isfinite(hi) and 0 < lo < hi < y[-1]):
        raise ValueError('Partial heating requires 0 < lower < upper < plate width')
    if partial['unheated_left_boundary'] != 'insulated':
        raise ValueError('Unheated left edge must be insulated')
    tol = 1e-12 * y[-1]
    mask = (y >= lo-tol) & (y <= hi+tol)
    if not mask.any():
        raise ValueError('No grid nodes in heated segment; refine the grid')
    return mask


def step_2d(old, rx, ry, left, right, mask):
    """Advance all nodes, then impose Dirichlet values; reflected ghosts elsewhere.

    On an insulated left node the x contribution is 2*rx*(T[j,1]-T[j,0]).
    On top/bottom, the corresponding y contribution is reflected. At an
    insulated corner both reflections apply. Dirichlet nodes take precedence.
    """
    p = np.pad(old, ((1,1),(1,1)), mode='reflect')
    lap_x = (p[1:-1,2:]-old)+(p[1:-1,:-2]-old)
    lap_y = (p[2:,1:-1]-old)+(p[:-2,1:-1]-old)
    new = old + rx*lap_x + ry*lap_y
    new[mask,0] = left
    new[:,-1] = right
    return new


def solve_2d(config, nx=51, ny=26, requested_dt=.1, *, partial=None, grid_api=None):
    """Return x,y,t,H[time,y,x]; optional partial case is a separate config overlay."""
    x,y,t,rx,ry = plate_time_grid(config,nx,ny,requested_dt,grid_api=grid_api)
    c = config['conditions']
    if c['top_boundary'] != 'insulated' or c['bottom_boundary'] != 'insulated':
        raise ValueError('This solver requires insulated y edges')
    if c['cold_boundary_temperature'] != c['initial_temperature'] or c['hot_boundary_temperature'] < c['initial_temperature']:
        raise ValueError('Require cold=initial and hot>=initial')
    mask = heated_mask(y,partial)
    H = np.empty((len(t),len(y),len(x)), dtype=np.float64)
    H[0] = c['initial_temperature']
    for n in range(1,len(t)):
        H[n] = step_2d(H[n-1],rx,ry,hot_boundary(c,t[n]),c['cold_boundary_temperature'],mask)
    return x,y,t,H
