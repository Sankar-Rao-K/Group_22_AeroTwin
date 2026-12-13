"""Config-driven manufactured sine-mode verification, not ramp-case validation."""
import numpy as np
from .solver_1d import rod_time_grid, step_1d, thermal_diffusivity


def error_metrics(reference, predicted):
    a, b = np.asarray(reference), np.asarray(predicted)
    if a.shape != b.shape or not a.size or not (np.isfinite(a).all() and np.isfinite(b).all()):
        raise ValueError('Require matching nonempty finite arrays')
    d = b-a
    return {'mae_K': float(np.mean(np.abs(d))), 'rmse_K': float(np.sqrt(np.mean(d*d))), 'max_error_K': float(np.max(np.abs(d)))}


def analytical_1d(config, nx=51, requested_dt=.1, *, grid_api=None):
    x, t, r = rod_time_grid(config, nx, requested_dt, grid_api=grid_api)
    a = thermal_diffusivity(config)
    L, duration = x[-1], t[-1]
    base = config['conditions']['initial_temperature']
    # Manufactured mode amplitude is a test choice, not a physical input.
    mode = 100 * np.sin(np.pi*x/L)
    old = base + mode
    for _ in t[1:]:
        old = step_1d(old, r, base, base)
    exact = base + mode*np.exp(-a*(np.pi/L)**2*duration)
    return error_metrics(exact, old)


def analytical_2d(config, nx=51, ny=26, requested_dt=.1, *, grid_api=None):
    """Manufactured sine/cosine mode with fixed x and insulated y edges."""
    from .solver_2d import plate_time_grid, step_2d
    x,y,t,rx,ry = plate_time_grid(config,nx,ny,requested_dt,grid_api=grid_api)
    a = thermal_diffusivity(config)
    L,W = x[-1],y[-1]
    base = config['conditions']['initial_temperature']
    mode = 100*np.cos(np.pi*y[:,None]/W)*np.sin(np.pi*x[None,:]/L)
    old = base+mode
    mask = np.ones(len(y),dtype=bool)
    for _ in t[1:]:
        old = step_2d(old,rx,ry,base,base,mask)
    exact = base+mode*np.exp(-a*((np.pi/L)**2+(np.pi/W)**2)*t[-1])
    return error_metrics(exact,old)
