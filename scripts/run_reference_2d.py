"""Generate the full-edge and proposed partial-edge plate reference cases."""
import argparse
import json
import runpy
from types import SimpleNamespace
from pathlib import Path
import numpy as np
from src.solver.solver_1d import thermal_diffusivity
from src.solver.solver_2d import solve_2d, heated_mask
from src.solver.validation import analytical_2d
from src.solver.export import export_npz, export_2d_sample, export_metadata


def select_partial_config(config, proposal_path):
    """Prefer the shared boundary definition; retain proposal fallback until merged."""
    partial = config.get("boundaries", {}).get("plate_partial")
    return partial if partial is not None else json.loads(proposal_path.read_text())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--config',type=Path,default=Path('config/material_config.json'))
    p.add_argument('--partial-config',type=Path,default=Path('config/partial_heating_proposal.json'))
    p.add_argument('--fixture',action='store_true',help='Explicit provisional test run; use test-only grid snapshot')
    p.add_argument('--output',type=Path,default=Path('data'))
    p.add_argument('--nx',type=int,default=51)
    p.add_argument('--ny',type=int,default=26)
    p.add_argument('--dt',type=float,default=.1)
    args = p.parse_args()
    grid_api = None
    if args.fixture:
        c = json.loads(args.config.read_text())
        grid_api = SimpleNamespace(**runpy.run_path(str(Path(__file__).resolve().parents[1]/'tests/fixtures/grid_snapshot.py')))
    else:
        from src.physics.config import load_config
        c = load_config(args.config)
    partial = select_partial_config(c, args.partial_config)
    out = args.output
    out.mkdir(parents=True,exist_ok=True)
    meta_path = out/'metadata.json'
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    if meta and (meta.get('config') != c or meta.get('nx') != args.nx or meta.get('fixture_mode') != args.fixture):
        raise ValueError('Existing metadata is for a different config/grid; regenerate Day 3 first or use a new output directory')
    cases = {}
    for name,option in [('default',None),('partial',partial)]:
        x,y,t,H = solve_2d(c,args.nx,args.ny,args.dt,partial=option,grid_api=grid_api)
        stem = 'reference_2d_'+name
        export_npz(out/(stem+'.npz'),x,t,H,y=y)
        export_2d_sample(out/(stem+'_sample.csv'),x,y,t,H)
        mask = heated_mask(y,option)
        cases[name] = {'file':stem+'.npz','sample':stem+'_sample.csv','shape':list(H.shape),'min_K':float(H.min()),'max_K':float(H.max()),'max_y_spread_K':float(np.ptp(H,axis=1).max()),'max_symmetry_error_K':float(np.max(np.abs(H-H[:,::-1,:]))),'heated_node_count':int(mask.sum()),'heated_node_y_range_m':[float(y[mask][0]),float(y[mask][-1])],'partial_config':option}
    v = analytical_2d(c,args.nx,args.ny,args.dt,grid_api=grid_api)
    meta.update(config=c,alpha_m2_s=thermal_diffusivity(c),nx=len(x),ny=len(y),dt_2d_s=float(t[1]-t[0]),shape_2d=list(H.shape),fixture_mode=args.fixture,method='FTCS; reflected ghosts on insulated boundaries; numerical reference')
    meta.setdefault('validation',{})['2d']=v
    meta['cases_2d']=cases
    export_metadata(meta_path,meta)
    print(json.dumps(meta,indent=2))
    # A shared colour scale makes y variation directly comparable.
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    for name in ('default','partial'):
        with np.load(out/('reference_2d_'+name+'.npz'),allow_pickle=False) as z:
            field=z['temperature_K'][-1]
        fig,ax=plt.subplots(figsize=(7.4,4.1),layout='constrained')
        im=ax.pcolormesh(x*1000,y*1000,field,shading='auto',cmap='inferno',vmin=c['conditions']['initial_temperature'],vmax=c['conditions']['hot_boundary_temperature'])
        ax.set(xlabel='x (mm)',ylabel='y (mm)',title=f'{name.capitalize()} heating at t = {t[-1]:g} s',aspect='equal',xlim=(0,x[-1]*1000),ylim=(0,y[-1]*1000))
        fig.colorbar(im,ax=ax,label='Temperature (K)')
        fig.savefig(out/('temperature_2d_'+name+'.png'),dpi=160)
        plt.close(fig)


if __name__=='__main__':
    main()
