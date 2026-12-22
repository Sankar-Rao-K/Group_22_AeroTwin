"""Export a trained rod checkpoint as an explicitly labelled 10 s profile CSV."""
from __future__ import annotations
import argparse
import csv
import json
from pathlib import Path
import numpy as np
import torch
from src.physics.config import load_config
from src.pinn.model import TemperatureNet


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--checkpoint',type=Path,default=Path('results/day9/day9_rod.pt'));p.add_argument('--output',type=Path,default=Path('dashboard/public/data/profile_day9.csv'));a=p.parse_args()
    config=load_config(); model=TemperatureNet.for_case(config,'rod')
    payload=torch.load(a.checkpoint,map_location='cpu',weights_only=True)
    model.load_state_dict(payload['state_dict']);model.eval()
    x=np.linspace(0,float(config['geometry']['length']),101);t=float(config['simulation']['duration'])
    X=np.column_stack((x,np.full_like(x,t)));temperature=model.predict(X)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(['x_m','temperature_K']);w.writerows(zip(x,temperature))
    metadata={'time_s':t,'source':'Day 9 trained 1D PINN checkpoint','fixture_mode':False,'is_3d_blade_solution':False,'checkpoint':str(a.checkpoint)}
    a.output.with_name('profile_day9_metadata.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
    print(f'Wrote reviewed-format profile to {a.output}; this is a 1D rod prediction, not a 3D blade field.')
if __name__=='__main__':main()
