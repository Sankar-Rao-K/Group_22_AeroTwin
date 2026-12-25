"""Reproduce the aligned partial-plate grid refinement study."""
import argparse
import json
from pathlib import Path

from src.physics.config import load_config
from src.solver.plate_refinement import refinement_study


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config",type=Path,default=None)
    p.add_argument("--levels",type=int,default=3)
    p.add_argument("--max-spacing-m",type=float,default=.001)
    p.add_argument("--dt",type=float,default=.025)
    p.add_argument("--exclude-m",type=float,default=.005)
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    try:
        result=refinement_study(load_config(a.config), levels=a.levels,
             max_spacing_m=a.max_spacing_m,base_dt=a.dt,exclusion_m=a.exclude_m)
    except (ValueError,RuntimeError) as exc:
        p.error(str(exc))
    data=json.dumps(result,indent=2,allow_nan=False)+"\n"
    if a.output:
        a.output.parent.mkdir(parents=True,exist_ok=True)
        a.output.write_text(data,encoding="utf-8")
    print(data,end="")


if __name__=="__main__":
    main()
