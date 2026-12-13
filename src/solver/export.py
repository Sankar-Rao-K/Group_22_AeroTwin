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
