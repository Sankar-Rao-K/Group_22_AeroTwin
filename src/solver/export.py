"""Reference data export: full NPZ, small CSV samples and JSON metadata."""
import csv
import json
from pathlib import Path
import numpy as np


def export_1d(path, x, t, history):
    if history.shape != (len(t),len(x)):
        raise ValueError('Expected (time,x) temperature array')
    with Path(path).open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['x_m','time_s','temperature_K'])
        for n, time in enumerate(t):
            w.writerows((xi,time,history[n,i]) for i,xi in enumerate(x))


def export_npz(path, x, t, history, y=None):
    fields = dict(x_m=x, time_s=t, temperature_K=history)
    expected = (len(t),len(x)) if y is None else (len(t),len(y),len(x))
    if history.shape != expected or not np.isfinite(history).all():
        raise ValueError('Invalid reference field')
    if y is not None:
        fields['y_m'] = y
    np.savez_compressed(path, **fields)


def export_profile(path, x, temperature):
    with Path(path).open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['x_m','temperature_K'])
        w.writerows(zip(x,temperature))


def export_metadata(path, data):
    Path(path).write_text(json.dumps(data,indent=2,allow_nan=False)+'\n',encoding='utf-8')


def export_2d(path, x, y, t, history):
    """CSV rows ordered time, y, x; x changes fastest."""
    if history.shape != (len(t),len(y),len(x)) or not np.isfinite(history).all():
        raise ValueError('Expected finite (time,y,x) temperature array')
    with Path(path).open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['x_m','y_m','time_s','temperature_K'])
        for n,time in enumerate(t):
            for j,yj in enumerate(y):
                w.writerows((xi,yj,time,history[n,j,i]) for i,xi in enumerate(x))


def export_2d_sample(path,x,y,t,history):
    """Keep first/middle/final time levels and limit CSV size to under 1 MB."""
    idx = np.unique([0,len(t)//2,len(t)-1])
    # Spatial subsampling retains both endpoints, with at most 8,000 rows.
    stride = 1
    while True:
        ix = np.unique(np.r_[np.arange(0,len(x),stride),len(x)-1])
        iy = np.unique(np.r_[np.arange(0,len(y),stride),len(y)-1])
        if len(idx)*len(ix)*len(iy) <= 8000:
            break
        stride += 1
    export_2d(path,x[ix],y[iy],t[idx],history[np.ix_(idx,iy,ix)])
    if Path(path).stat().st_size >= 1_000_000:
        raise ValueError('CSV sample exceeds data-contract limit')
