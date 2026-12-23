"""Turn a plate-comparison result into a run record the API can store (Pavan, 23 Dec 2026).

The API (api/database.py, Babur) stores runs in SQLite. It needs:
    metrics: case, mae_K, rmse_K, max_abs_K, rel_l2_rise, seed (int), adam_steps (int >= 1)
    history: 1 to 10000 records, each {"step": int >= 1, strictly increasing, "total": finite >= 0}
This module builds that from one results/day12/<variant>.json written by scripts/compare_plate_runs.py,
and adds what the API doesn't require but a reader needs: variant, status, aligned scores, source.
"""
from __future__ import annotations

import math

REQUIRED = ("case", "mae_K", "rmse_K", "max_abs_K", "rel_l2_rise")
MAX_HISTORY = 10000


def clean_history(history) -> list:
    """Keep records with an integer step >= 1 and a finite total, in strictly increasing step order.
    DeepXDE logs step 0 (before training); the API wants steps from 1, so that record is dropped."""
    out, last = [], 0
    for rec in history or []:
        step, total = rec.get("step"), rec.get("total")
        if not isinstance(step, int) or step <= last or not isinstance(total, (int, float)) or not math.isfinite(total) or total < 0:
            continue
        out.append({k: v for k, v in rec.items() if not isinstance(v, float) or math.isfinite(v)})
        last = step
    if len(out) > MAX_HISTORY:                      # keep the first and last, thin the middle
        keep = sorted({round(i * (len(out) - 1) / (MAX_HISTORY - 1)) for i in range(MAX_HISTORY)})
        out = [out[i] for i in keep]
    return out


def payload_from_result(row: dict, allow_smoke: bool = False) -> dict:
    if "skipped" in row:
        raise ValueError(f"{row.get('variant')} was skipped: {row['skipped']}")
    if row.get("status") == "smoke" and not allow_smoke:
        raise ValueError(f"{row.get('variant')} is a smoke run (a few steps to check the code); not storing it as a result")
    legacy = dict(row.get("legacy") or {})
    missing = [k for k in REQUIRED if k not in legacy]
    if missing:
        raise ValueError(f"{row.get('variant')}: legacy metrics lack {missing}; re-run scripts/compare_plate_runs.py (Day 13 version)")
    history = clean_history(row.get("history"))
    if not history:
        raise ValueError(f"{row.get('variant')}: no usable loss history")
    metrics = {**legacy, "seed": int(row["seed"]), "adam_steps": int(row["steps"]), "variant": row["variant"],
               "status": row.get("status", "unknown"), "train_seconds": row.get("train_seconds"),
               "aligned": row.get("aligned"), "source": "scripts/compare_plate_runs.py"}
    return {"metrics": metrics, "history": history}
