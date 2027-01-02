"""Generate the 1D rod numerical reference from the shared configuration."""
import argparse
import json
import numpy as np
import runpy
from types import SimpleNamespace
from pathlib import Path
from src.solver.solver_1d import solve_1d, thermal_diffusivity
from src.solver.validation import analytical_1d
from src.solver.export import export_1d, export_npz, export_profile, export_metadata


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--config',type=Path,default=Path('config/material_config.json'))
    p.add_argument('--fixture',action='store_true',help='Use explicit historical/provisional JSON for local testing before the team loader is merged')
    p.add_argument('--output',type=Path,default=Path('data'))
    p.add_argument('--nx',type=int,default=51)
    p.add_argument('--dt',type=float,default=.1)
    args = p.parse_args()
    grid_api = None
    if args.fixture:
        c = json.loads(args.config.read_text(encoding='utf-8'))
        grid_api = SimpleNamespace(**runpy.run_path(str(Path(__file__).resolve().parents[1] / "tests/fixtures/grid_snapshot.py")))
    else:
        from src.physics.config import load_config
        c = load_config(args.config)
    x,t,H = solve_1d(c,args.nx,args.dt,grid_api=grid_api)
    out = args.output
    out.mkdir(parents=True,exist_ok=True)
    export_npz(out/'reference_1d.npz',x,t,H)
    # Always include both time endpoints, even when the level count changes.
    indices = np.unique(np.r_[np.arange(0, len(t), max(1, len(t)//10)), len(t)-1])
    export_1d(out/'reference_1d_sample.csv', x, t[indices], H[indices])
    export_profile(out/'profile_final.csv', x, H[-1])
    # Compatibility with the Week 1 dashboard: never label another time as 10 s.
    if abs(t[-1]-10) < 1e-12:
        export_profile(out/'profile_10s.csv',x,H[-1])
    v = {'1d':analytical_1d(c,args.nx,args.dt,grid_api=grid_api),'1d_refined':analytical_1d(c,2*args.nx-1,args.dt/4,grid_api=grid_api)}
    metadata = {'config':c,'alpha_m2_s':thermal_diffusivity(c),'nx':len(x),'dt_1d_s':float(t[1]-t[0]),'shape_1d':list(H.shape),'validation':v,'method':'FTCS; uniform heating; numerical reference','fixture_mode':args.fixture, 'profile':{'file':'profile_final.csv','time_s':float(t[-1]),'legacy_10s_file':'profile_10s.csv' if abs(t[-1]-10)<1e-12 else None}}
    export_metadata(out/'metadata.json',metadata)
    print(json.dumps(metadata,indent=2))


if __name__=='__main__':
    main()
