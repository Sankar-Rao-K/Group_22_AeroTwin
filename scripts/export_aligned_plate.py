"""Export aligned partial-plate snapshots with explicit reference provenance.

This is a sampled-time numerical reference, not a full history or PINN result.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from src.physics.config import load_config
from src.solver.solver_1d import thermal_diffusivity
from src.solver.plate_refinement import aligned_plate_counts, solve_partial_snapshots


def export(config, output, *, spacing_m=.0005, dt=.00625, times=None):
    output=Path(output)
    if output.suffix.lower()!=".npz":
        raise ValueError("output must end in .npz")
    if times is None:
        end=float(config["simulation"]["duration"])
        times=sorted(set([v for v in [0.,1.,2.,5.,10.] if v<=end]+[end]))
    nx,ny=aligned_plate_counts(config,spacing_m)
    x,y,t,H,grid=solve_partial_snapshots(config,nx,ny,dt,times)
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open("wb") as f:
        np.savez_compressed(f,x_m=x,y_m=y,time_s=t,temperature_K=H)
    report={"case":"plate_partial_2d","source":"finite_difference_reference",
            "reference_status":"aligned_candidate_review_required",
            "full_time_history":False,"is_3d_blade_solution":False,
            "shape":list(H.shape),"array_order":["time","y","x"],
            "units":{"x_m":"m","y_m":"m","time_s":"s","temperature_K":"K"},
            "sample_times_s":t.tolist(),"grid":grid,
            "alpha_m2_s":thermal_diffusivity(config),
            "config_sha256":hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest(),
            "file_sha256":hashlib.sha256(output.read_bytes()).hexdigest()}
    output.with_suffix(".json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config",type=Path)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--spacing-m",type=float,default=.0005)
    p.add_argument("--dt",type=float,default=.00625)
    p.add_argument("--times",type=float,nargs="+")
    a=p.parse_args()
    try:
        report=export(load_config(a.config),a.output,spacing_m=a.spacing_m,dt=a.dt,times=a.times)
    except (ValueError,RuntimeError,OSError) as exc:
        p.error(str(exc))
    print(json.dumps(report,indent=2,allow_nan=False))


if __name__=="__main__":
    main()
