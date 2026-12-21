"""Config-driven manufactured-mode and heating-ramp verification."""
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


def ramp_exact(config, x, time):
    """Semi-infinite solid with uniform initial T and a linear ramp then hold.

    The integral of the step response erfc(x/(2*sqrt(alpha*t))) gives
    F(x,t). Subtract a delayed F to stop the ramp at ramp_seconds.
    Supports NumPy broadcasting (use time[:, None] for a time-by-x field).
    This is not an exact finite-rod solution; check the right-edge mismatch.
    """
    from scipy.special import erfc

    x, time = np.broadcast_arrays(np.asarray(x, dtype=float),
                                  np.asarray(time, dtype=float))
    if not (np.isfinite(x).all() and np.isfinite(time).all()) or np.any(x < 0) or np.any(time < 0):
        raise ValueError('Positions and times must be finite and nonnegative')
    alpha = thermal_diffusivity(config)
    c = config['conditions']
    base, hot, ramp = (c[k] for k in ('initial_temperature',
                                      'hot_boundary_temperature',
                                      'heating_ramp_seconds'))
    if (not np.isfinite([base, hot, ramp]).all() or ramp <= 0 or
            hot < base or c['cold_boundary_temperature'] != base):
        raise ValueError('Require finite hot>=initial=cold and positive ramp duration')

    def integrated_step(age):
        result = np.zeros_like(age)
        valid = age > 0
        s, z = age[valid], x[valid]
        eta = z / (2 * np.sqrt(alpha * s))
        result[valid] = s * ((1 + 2 * eta**2) * erfc(eta)
                              - 2 * eta / np.sqrt(np.pi) * np.exp(-eta**2))
        # Protect the far-field result from tiny negative roundoff.
        return np.maximum(result, 0)

    return base + (hot-base)/ramp * (integrated_step(time) -
                                       integrated_step(time-ramp))


def _right_boundary_bound(config):
    """Upper bound on thick-body temperature rise at L over the run.

    A full hot-temperature step at t=0 bounds the monotone ramp from above.
    Computing the rise directly retains precision when it is far below 1 K.
    The maximum principle also bounds the finite-rod correction by this rise.
    """
    from scipy.special import erfc
    c = config['conditions']
    eta = config['geometry']['length']/(2*np.sqrt(
        thermal_diffusivity(config)*config['simulation']['duration']))
    return float((c['hot_boundary_temperature']-c['initial_temperature'])*erfc(eta))


def _snapshots(t, history, times):
    """Sample at specified physical times; interpolate only when off-grid."""
    times = np.asarray(times, dtype=float)
    if (times.ndim != 1 or not times.size or not np.isfinite(times).all()
            or np.any(times < t[0]) or np.any(times > t[-1])
            or np.any(np.diff(times) <= 0)):
        raise ValueError('Sample times must be increasing and inside the simulation')
    return np.stack([np.interp(times, t, history[:, i])
                     for i in range(history.shape[1])], axis=1)


def _order(previous, current):
    return float(np.log2(previous/current)) if previous > 0 and current > 0 else None


def production_ramp_error(config, nx=51, requested_dt=.1, *,
                          times=(1., 2., 5., 10.), grid_api=None):
    """Compare the unchanged production-grid solver to the thick-body formula."""
    from .solver_1d import solve_1d

    x, t, history = solve_1d(config, nx, requested_dt, grid_api=grid_api)
    actual = _snapshots(t, history, times)
    reference = ramp_exact(config, x[None, :], np.asarray(times)[:, None])
    return {
        'nx': len(x), 'dx_m': float(x[1]-x[0]), 'dt_s': float(t[1]-t[0]),
        'r': float(thermal_diffusivity(config)*(t[1]-t[0])/(x[1]-x[0])**2),
        'exact_error': error_metrics(reference, actual),
        'by_time': [{'time_s': float(s), **error_metrics(e, a)}
                    for s, e, a in zip(times, reference, actual)],
        'right_boundary_mismatch_bound_K': _right_boundary_bound(config),
    }


def ramp_refinement(config, *, coarse_dx=.004, coarse_dt=.2, levels=4,
                    times=(1., 2., 5., 10.), grid_api=None):
    """Nested FTCS grids; halve dx and quarter dt at each level.

    Defaults align all four requested times and ramp end on every grid.
    Compare at common spatial nodes to the finest numerical solution as well
    as to the semi-infinite closed form. The finest self-error is reported as
    None (not independent evidence of accuracy). Use the exact errors for
    unbiased observed orders; fine-reference orders are also recorded.
    """
    from .solver_1d import solve_1d

    if (not isinstance(levels, int) or isinstance(levels, bool) or levels < 2
            or not np.isfinite([coarse_dx, coarse_dt]).all()
            or coarse_dx <= 0 or coarse_dt <= 0):
        raise ValueError('Require at least two levels and positive finite steps')
    length = config['geometry']['length']
    intervals = max(2, round(length/coarse_dx))
    alpha = thermal_diffusivity(config)
    rows, sampled = [], []
    for level in range(levels):
        nx = intervals*2**level + 1
        x, t, history = solve_1d(config, nx, coarse_dt/4**level, grid_api=grid_api)
        dx, dt = float(x[1]-x[0]), float(t[1]-t[0])
        if level == 0:
            # Use the actual coarse step after any stability cap or rounding.
            coarse_dt = dt
        data = _snapshots(t, history, times)
        exact = ramp_exact(config, x[None, :], np.asarray(times)[:, None])
        row = {'nx': len(x), 'dx_m': dx, 'dt_s': dt, 'r': float(alpha*dt/dx**2),
               'exact_error': error_metrics(exact, data), 'by_time': [],
               'max_snapshot_time_offset_s': float(max(min(abs(t-s)) for s in times))}
        for s, e, a in zip(times, exact, data):
            row['by_time'].append({'time_s': float(s), 'exact_error': error_metrics(e, a)})
        sampled.append((x, data))
        rows.append(row)

    finest_x, finest_data = sampled[-1]
    for i, (row, (x, data)) in enumerate(zip(rows, sampled)):
        stride = 2**(levels-1-i)
        if not np.allclose(x, finest_x[::stride], rtol=0, atol=1e-12):
            raise ValueError('Shared grids do not provide nested uniform nodes')
        if i == levels-1:
            row['fine_error'] = None
            for point in row['by_time']:
                point['fine_error'] = None
        else:
            fine = finest_data[:, ::stride]
            row['fine_error'] = error_metrics(fine, data)
            for point, ref, pred in zip(row['by_time'], fine, data):
                point['fine_error'] = error_metrics(ref, pred)
        previous = rows[i-1] if i else None
        for target, prev in [(row, previous)] + [
            (point, previous['by_time'][j] if previous else None)
            for j, point in enumerate(row['by_time'])
        ]:
            for kind in ('exact', 'fine'):
                key = kind+'_error'
                target[kind+'_order'] = (
                    _order(prev[key]['max_error_K'], target[key]['max_error_K'])
                    if prev and prev[key] is not None and target[key] is not None else None
                )
    return {
        'alpha_m2_s': alpha, 'times_s': [float(s) for s in times],
        'rows': rows,
        'right_boundary_mismatch_bound_K': _right_boundary_bound(config),
    }
