"""Send plate-comparison results to the API, which stores them in its SQLite database (Pavan, 23 Dec 2026).

    uvicorn api.main:app                                     # in another window
    python -m scripts.submit_runs results/day12 --dry-run    # check the records only, send nothing
    python -m scripts.submit_runs results/day12              # send band.json, depth.json, deepxde.json

Smoke runs (fewer than 1000 steps) are refused unless --allow-smoke is given, so a 30-step test can't end
up looking like a result in the dashboard's run list. Every record is checked with the API's own
validate_payload() before it is sent.
"""
from __future__ import annotations

import argparse
import json
import urllib.request
from pathlib import Path

from api.database import validate_payload
from src.pinn.run_records import payload_from_result

VARIANTS = ("band", "depth", "deepxde")


def http_post(url: str, payload: dict) -> dict:
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"},
                                 method="POST")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def submit(folder, api="http://127.0.0.1:8000", allow_smoke=False, dry_run=False, post=http_post) -> list:
    folder = Path(folder)
    report = []
    for v in VARIANTS:
        f = folder / f"{v}.json"
        if not f.exists():
            report.append({"variant": v, "result": "no file"})
            continue
        try:
            payload = payload_from_result(json.loads(f.read_text(encoding="utf-8")), allow_smoke)
            validate_payload(payload)
        except ValueError as e:
            report.append({"variant": v, "result": f"not sent: {e}"})
            continue
        if dry_run:
            report.append({"variant": v, "result": "valid (dry run, not sent)"})
            continue
        stored = post(f"{api.rstrip('/')}/runs/pinn", payload)
        report.append({"variant": v, "result": f"stored as run {stored['id']}", "id": stored["id"]})
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("folder", type=Path, nargs="?", default=Path("results/day12"))
    p.add_argument("--api", default="http://127.0.0.1:8000")
    p.add_argument("--allow-smoke", action="store_true", help="also send smoke runs (for demos and tests only)")
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()
    for r in submit(a.folder, a.api, a.allow_smoke, a.dry_run):
        print(f"{r['variant']:8s} {r['result']}")


if __name__ == "__main__":
    main()
