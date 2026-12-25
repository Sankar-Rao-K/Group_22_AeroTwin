"""Summarize seeded Week 2 collocation coverage for the partial plate."""
from __future__ import annotations
import argparse
import json
import numpy as np
from src.physics.config import load_config
from src.physics.derived import alpha
from src.pinn.problems import PlatePartial2D, Sizes


def audit(count: int, seed: int) -> dict:
    config=load_config()
    problem=PlatePartial2D(config,Sizes(pde=count,boundary=max(100,count//5)))
    batch=problem.batch(np.random.default_rng(seed))
    pde=batch['pde']
    front=min(float(config['geometry']['length']),4*np.sqrt(alpha(config)*float(config['simulation']['duration'])))
    dX,dtarget=batch['dirichlet']
    nX,normals=batch['neumann']
    return {'seed':seed,'requested_pde_points':count,'pde_shape':list(pde.shape),
            'front_band_m':front,'pde_fraction_inside_front_band':float(np.mean(pde[:,0]<=front)),
            'dirichlet_shape':list(dX.shape),'dirichlet_target_shape':list(dtarget.shape),
            'neumann_shape':list(nX.shape),'normal_shape':list(normals.shape),
            'pde_min':pde.min(axis=0).tolist(),'pde_max':pde.max(axis=0).tolist()}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--count',type=int,default=3000);p.add_argument('--seed',type=int,default=2026);a=p.parse_args()
    if a.count<1:p.error('--count must be positive')
    print(json.dumps(audit(a.count,a.seed),indent=2))
if __name__=='__main__':main()
