"""Run Day 5 ramp verification and write reproducible JSON and convergence plot."""
import argparse
import json
from pathlib import Path
import runpy
from types import SimpleNamespace

from src.solver.validation import ramp_refinement, production_ramp_error


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--config', type=Path, default=Path('config/material_config.json'))
    p.add_argument('--fixture', action='store_true', help='Use test-only grid snapshot')
    p.add_argument('--material', type=float, nargs=3, metavar=('K', 'RHO', 'CP'),
                   help='Override thermal conductivity, density and heat capacity for a sensitivity run')
    p.add_argument('--label', default='Shared configuration')
    p.add_argument('--name', default='ramp_convergence')
    p.add_argument('--output', type=Path, default=Path('docs/daily/2026-12-15'))
    p.add_argument('--times', type=float, nargs='+', default=[1., 2., 5., 10.])
    args = p.parse_args()
    if Path(args.name).name != args.name or args.name in ('.', '..', ''):
        p.error('--name must be a filename stem')
    grid_api = None
    if args.fixture:
        config = json.loads(args.config.read_text())
        grid_api = SimpleNamespace(**runpy.run_path(str(
            Path(__file__).resolve().parents[1]/'tests/fixtures/grid_snapshot.py')))
    else:
        from src.physics.config import load_config
        config = load_config(args.config)
    if args.material:
        config = dict(config)
        config['material'] = dict(config['material'], name=args.label)
        config['material'].update(zip(
            ('thermal_conductivity', 'density', 'specific_heat_capacity'), args.material))

    result = ramp_refinement(config, times=args.times, grid_api=grid_api)
    result.update(label=args.label, config=config, fixture_mode=args.fixture,
                  material_override=args.material,
                  production=production_ramp_error(config, times=args.times, grid_api=grid_api))
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output/(args.name+'.json')).write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')

    print(args.label, '| alpha =', result['alpha_m2_s'], 'm²/s')
    print('dx(mm)   dt(s)       r        exact max(K)    order   finest max(K)')
    for row in result['rows']:
        e = row['exact_error']['max_error_K']
        f = row['fine_error']
        order = row['exact_order']
        print(f"{row['dx_m']*1000:6.2f}  {row['dt_s']:10.6f}  {row['r']:8.5f}  "
              f"{e:14.6g}  {order if order is not None else float('nan'):6.3f}  "
              f"{f['max_error_K'] if f else float('nan'):14.6g}")
    print('Production-grid max error (K):', result['production']['exact_error']['max_error_K'])
    print('Semi-infinite right-boundary mismatch bound (K):', result['right_boundary_mismatch_bound_K'])

    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    rows = result['rows']
    dx = [r['dx_m']*1000 for r in rows]
    error = [r['exact_error']['max_error_K'] for r in rows]
    fine = [r['fine_error']['max_error_K'] for r in rows[:-1]]
    fig, ax = plt.subplots(figsize=(7.2, 4.8), layout='constrained')
    ax.loglog(dx, error, 'o-', color='#1b6ca8', label='Analytical max error')
    ax.loglog(dx[:-1], fine, 's--', color='#d97706', label='Finest-grid max error')
    ax.loglog(dx, [error[0]*(d/dx[0])**2 for d in dx], ':', color='#64748b', label='Second-order guide')
    ax.set(xticks=dx, xticklabels=[f'{d:g}' for d in dx],
           xlabel='Spatial step Δx (mm)', ylabel='Maximum temperature error (K)',
           title='Ramp-case grid refinement\n'+args.label)
    ax.set_xticks([], minor=True)
    ax.grid(True, which='major', alpha=.25)
    ax.legend()
    fig.savefig(args.output/(args.name+'.png'), dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    main()
