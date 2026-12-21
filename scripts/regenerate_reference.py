"""Regenerate, audit, and publish all Week 1 numerical reference artifacts.

Runs the existing rod/plate CLI in a temporary directory; only validated
generated files are moved into the requested output directory. No fixture
fallback is permitted. Full NPZ fields are locally generated and git-ignored.
"""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

from src.physics.config import load_config
from src.geometry import grids
from src.solver.solver_1d import thermal_diffusivity, hot_boundary
from src.solver.solver_2d import heated_mask
from src.solver.validation import production_ramp_error, ramp_refinement
from src.solver.export import export_metadata

ROOT = Path(__file__).resolve().parents[1]
STEMS = ('reference_1d', 'reference_2d_default', 'reference_2d_partial')


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def uniform_axis(vector, end, name):
    require(vector.ndim == 1 and len(vector) >= 2 and np.isfinite(vector).all(),
            f'{name} must be a finite one-dimensional grid')
    require(np.isclose(vector[0], 0, rtol=0, atol=1e-12) and
            np.isclose(vector[-1], end, rtol=0, atol=1e-12),
            f'{name} must include the configured endpoints')
    h = np.diff(vector)
    require(np.all(h > 0) and np.allclose(h, h[0], rtol=1e-10, atol=1e-12),
            f'{name} must be uniform and increasing')
    return float(h[0])


def positions(values, axis):
    # CSV coordinates are emitted from the axis values themselves. Allow
    # harmless roundoff in parsing, but reject off-grid values.
    inds = np.searchsorted(axis, values)
    left = np.maximum(inds-1, 0)
    right = np.minimum(inds, len(axis)-1)
    best = np.where(np.abs(values-axis[left]) < np.abs(values-axis[right]), left, right)
    require(np.allclose(axis[best], values, rtol=0, atol=1e-12), 'CSV coordinate is off-grid')
    return best


def read_csv(path, expected):
    require(path.stat().st_size < 1_000_000, f'{path.name} exceeds the sample size limit')
    with path.open(newline='', encoding='utf-8') as f:
        reader = csv.reader(f)
        require(next(reader, None) == expected, f'Invalid header in {path.name}')
        rows = np.array([[float(v) for v in row] for row in reader])
    require(rows.ndim == 2 and rows.shape[1] == len(expected) and
            len(rows) > 0 and np.isfinite(rows).all(), f'Invalid values in {path.name}')
    return rows


def inspect_sample(path, axes, h):
    # NPZ axes are ordered (time, [y], x); CSV columns are (x,[y],time,T).
    plate = len(axes) == 3
    columns = ['x_m','y_m','time_s','temperature_K'] if plate else ['x_m','time_s','temperature_K']
    rows = read_csv(path, columns)
    xidx = positions(rows[:,0], axes[-1])
    tidx = positions(rows[:,-2], axes[0])
    indices = (tidx, positions(rows[:,1], axes[1]), xidx) if plate else (tidx,xidx)
    flat = np.ravel_multi_index(indices, h.shape)
    require(np.all(np.diff(flat)>0), f'{path.name} rows are not in time/y/x order')
    for idx,axis in zip(indices,axes):
        require(idx.min()==0 and idx.max()==len(axis)-1, f'{path.name} misses an axis endpoint')
    unique = [np.unique(i) for i in indices]
    require(len(rows)==int(np.prod([len(i) for i in unique])),
            f'{path.name} does not cover the Cartesian sample grid')
    require(np.allclose(rows[:,-1], h[indices], atol=1e-9, rtol=0),
            f'{path.name} differs from the full field')
    return len(rows)


def read_field(directory, stem, config):
    plate = stem != 'reference_1d'
    with np.load(directory/(stem+'.npz'), allow_pickle=False) as z:
        keys = {'x_m','time_s','temperature_K'} | ({'y_m'} if plate else set())
        require(set(z.files)==keys, f'{stem}: invalid NPZ keys')
        x,t,h = z['x_m'],z['time_s'],z['temperature_K']
        y = z['y_m'] if plate else None
    dx = uniform_axis(x, config['geometry']['length'], 'x')
    dt = uniform_axis(t, config['simulation']['duration'], 'time')
    dy = uniform_axis(y, config['geometry']['width'], 'y') if plate else None
    axes = (t,y,x) if plate else (t,x)
    require(h.shape==tuple(len(a) for a in axes) and h.dtype==np.float64
            and np.isfinite(h).all(), f'{stem}: invalid field shape, dtype or values')
    c = config['conditions']
    base, hot, cold = c['initial_temperature'],c['hot_boundary_temperature'],c['cold_boundary_temperature']
    require(h.min() >= base-1e-9 and h.max() <= hot+1e-9, f'{stem}: temperature outside range')
    require(np.allclose(h[0],base,rtol=0,atol=1e-9), f'{stem}: invalid initial condition')
    require(np.allclose(h[..., -1], cold,rtol=0,atol=1e-9), f'{stem}: invalid cold boundary')
    expected = hot_boundary(c,t)
    if plate:
        partial = config['boundaries']['plate_partial'] if stem.endswith('partial') else None
        mask = heated_mask(y,partial)
        require(np.allclose(h[:,mask,0],expected[:,None],rtol=0,atol=1e-9),
                f'{stem}: invalid heated boundary')
    else:
        require(np.allclose(h[:,0],expected,rtol=0,atol=1e-9),
                f'{stem}: invalid heated boundary')
    rsum = thermal_diffusivity(config)*dt*(1/dx**2+(1/dy**2 if plate else 0))
    require(rsum<=.45+1e-12, f'{stem}: exceeds safety-adjusted explicit stability limit')
    count = inspect_sample(directory/(stem+'_sample.csv'), axes,h)
    stats = {'shape':list(h.shape), 'values':int(h.size), 'dtype':str(h.dtype),
             'min_K':float(h.min()),'max_K':float(h.max()),'dt_s':dt,'dx_m':dx,
             'dy_m':dy,'diffusion_number_sum':float(rsum),'csv_rows':int(count)}
    if plate:
        stats.update(max_y_spread_K=float(np.ptp(h,axis=1).max()),
                     max_interior_y_spread_K=float(np.ptp(h[:,:,1:-1],axis=1).max()),
                     max_symmetry_error_K=float(np.abs(h-h[:,::-1,:]).max()))
        if stem.endswith('default'):
            require(stats['max_y_spread_K']<1e-9, 'Uniform plate varies across y')
        elif hot>base and expected[-1]>base and len(x)>2:
            require(stats['max_interior_y_spread_K']>0, 'Partial plate has no interior y variation')
            if np.array_equal(mask,mask[::-1]):
                require(stats['max_symmetry_error_K']<1e-8,'Symmetric heating produced asymmetric field')
    return axes,h,stats


def audit(directory, config):
    directory = Path(directory)
    meta = json.loads((directory/'metadata.json').read_text())
    require(meta.get('config')==config and meta.get('fixture_mode') is False,
            'Metadata does not describe the selected sourced configuration')
    require(np.isclose(meta['alpha_m2_s'], thermal_diffusivity(config), rtol=1e-12, atol=0),
            'Metadata diffusivity differs from configuration')
    cases = {stem:read_field(directory,stem,config) for stem in STEMS}
    rod_axes,rod,rod_stats = cases[STEMS[0]]
    plate_axes,default,default_stats = cases[STEMS[1]]
    partial_axes,_,partial_stats = cases[STEMS[2]]
    require(meta['shape_1d']==rod_stats['shape'] and meta['shape_2d']==default_stats['shape'],
            'Array shapes do not agree with metadata')
    require(meta['nx']==len(rod_axes[-1]) and meta['ny']==len(plate_axes[1]),
            'Grid counts do not agree with metadata')
    require(all(np.array_equal(a,b) for a,b in zip(plate_axes,partial_axes)),
            'Default and partial plate grids differ')
    require(np.array_equal(rod_axes[-1],plate_axes[-1]),'Rod and plate x grids differ')
    require(np.isclose(meta['dt_1d_s'],rod_stats['dt_s']) and
            np.isclose(meta['dt_2d_s'],default_stats['dt_s']), 'Metadata time steps differ')
    require(meta['cases_2d']['partial']['partial_config']==config['boundaries']['plate_partial'],
            'Partial boundary provenance differs from shared config')
    rod_plate_diff = None
    if np.array_equal(rod_axes[0],plate_axes[0]):
        rod_plate_diff = float(np.abs(default[:,0,:]-rod).max())
        require(rod_plate_diff<1e-8, 'Uniform plate and rod disagree on matching grids')
    profile_names = ['profile_final.csv']
    if np.isclose(rod_axes[0][-1],10,rtol=0,atol=1e-12):
        profile_names.append('profile_10s.csv')
    for name in profile_names:
        rows = read_csv(directory/name,['x_m','temperature_K'])
        require(rows.shape==(len(rod_axes[-1]),2) and
                np.allclose(rows[:,0],rod_axes[-1],rtol=0,atol=1e-12) and
                np.allclose(rows[:,1],rod[-1],rtol=0,atol=1e-9),
                f'{name}: does not match final rod profile')
    return {'cases':{stem:cases[stem][2] for stem in STEMS},
            'uniform_plate_rod_max_difference_K':rod_plate_diff,
            'profile_time_s':float(rod_axes[0][-1]),'profiles':profile_names}


def sourced_config(path):
    config = load_config(path)
    require(config.get('status')=='sourced',
            'Day 7 requires a sourced shared config, not the historical fixture')
    return config


def regenerate(config_path, output, *, nx=51, ny=26, dt=.1):
    config_path,output=Path(config_path).resolve(),Path(output).resolve()
    config=sourced_config(config_path)
    output.mkdir(parents=True,exist_ok=True)
    # Refuse to leave a misleading legacy 10-second profile in another run.
    if not np.isclose(config['simulation']['duration'],10,rtol=0,atol=1e-12):
        require(not (output/'profile_10s.csv').exists(),
                'Use a new output directory for non-10-second runs with an existing legacy profile')
    with tempfile.TemporaryDirectory(prefix='.day7-',dir=output.parent) as tmp:
        stage=Path(tmp)
        common=['--config',str(config_path),'--output',str(stage),'--nx',str(nx),'--dt',str(dt)]
        for module,extra in [('scripts.run_reference',[]),('scripts.run_reference_2d',['--ny',str(ny)])]:
            run=subprocess.run([sys.executable,'-m',module,*common,*extra],
                               cwd=ROOT,capture_output=True,text=True)
            if run.returncode:
                raise RuntimeError(f'{module} failed:\n{run.stdout}\n{run.stderr}')
        checks=audit(stage,config)
        meta=json.loads((stage/'metadata.json').read_text())
        duration=float(config['simulation']['duration'])
        times=sorted(set([x for x in (1.,2.,5.,10.) if x<=duration]+[duration]))
        production=production_ramp_error(config,nx,dt,times=times,grid_api=grids)
        refine=ramp_refinement(config,times=times,grid_api=grids)
        meta['validation']['ramp_production']=production
        meta['validation']['ramp_refinement']={
            'times_s':times,'right_boundary_mismatch_bound_K':refine['right_boundary_mismatch_bound_K'],
            'levels':[{'dx_m':r['dx_m'],'dt_s':r['dt_s'],'r':r['r'],
                       'max_exact_error_K':r['exact_error']['max_error_K'],
                       'exact_order':r['exact_order']} for r in refine['rows']]}
        meta['reference_audit']=checks
        meta['provenance']={
            'config_sha256':digest(config_path),
            'grid_sha256':digest(ROOT/'src/geometry/grids.py'),
            'config_loader_sha256':digest(ROOT/'src/physics/config.py'),
            'material_status':config['status'],
            'boundary_status':config['boundaries'].get('status','unspecified'),
            'generation':'scripts.regenerate_reference (shared config; no fixture fallback)'}
        meta['file_sha256']={p.name:digest(p) for p in sorted(stage.iterdir()) if p.name!='metadata.json'}
        export_metadata(stage/'metadata.json',meta)
        # Publication is staged and audited before replacement. Metadata is
        # replaced last so it describes the successfully generated outputs.
        for p in sorted(stage.iterdir(),key=lambda p:p.name=='metadata.json'):
            os.replace(p,output/p.name)
    return meta


def verify(output, config_path):
    config_path=Path(config_path).resolve()
    output=Path(output)
    config=sourced_config(config_path)
    checks=audit(output,config)
    meta=json.loads((output/'metadata.json').read_text())
    require(meta['provenance']['config_sha256']==digest(config_path),'Configuration hash mismatch')
    require(meta['provenance']['grid_sha256']==digest(ROOT/'src/geometry/grids.py'),'Grid hash mismatch')
    require(meta['provenance']['config_loader_sha256']==digest(ROOT/'src/physics/config.py'),
            'Configuration loader hash mismatch')
    require(meta['reference_audit']==checks,'Recorded audit differs from recomputed audit')
    expected = {stem+suffix for stem in STEMS for suffix in ('.npz','_sample.csv')}
    expected.update(checks['profiles'])
    expected.update(('temperature_2d_default.png','temperature_2d_partial.png'))
    require(set(meta['file_sha256'])==expected,'Artifact hash manifest is incomplete or unexpected')
    for name,sha in meta['file_sha256'].items():
        require(Path(name).name==name and digest(output/name)==sha, f'Artifact hash mismatch: {name}')
    return checks


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--config',type=Path,default=ROOT/'config/material_config.json')
    p.add_argument('--output',type=Path,default=ROOT/'data')
    p.add_argument('--nx',type=int,default=51)
    p.add_argument('--ny',type=int,default=26)
    p.add_argument('--dt',type=float,default=.1)
    p.add_argument('--verify-only',action='store_true',help='Audit already-generated arrays and samples')
    args=p.parse_args()
    if not args.verify_only:
        regenerate(args.config,args.output,nx=args.nx,ny=args.ny,dt=args.dt)
    checks=verify(args.output,args.config)
    print(json.dumps(checks,indent=2))
    print('Validated numerical reference:',args.output)


if __name__=='__main__':
    main()
