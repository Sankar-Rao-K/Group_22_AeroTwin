"""Export the partly heated plate's reference field at 10 s for the dashboard (Shankar, 22 Dec 2026).

    python -m scripts.export_plate_field

The dashboard asks Babur's API for the plate field (GET /reference/plate/field). When the API isn't running it shows
this file instead, so the file is made by the same code the API uses (api/reference.py, ReferenceService.plate_field):
partial heating, the 2 mm legacy grid (51 x 26 nodes), t = 10 s.
Writes dashboard/public/data/plate_partial_10s.json in the API's own format plus a "meta" block.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from api.reference import ReferenceService

OUT = Path(__file__).resolve().parents[1] / "dashboard" / "public" / "data" / "plate_partial_10s.json"


def export(output: Path = OUT, time_s: float | None = None) -> dict:
    service = ReferenceService()
    t = service.duration if time_s is None else float(time_s)
    field = service.plate_field(t, "partial", "legacy")
    band = service.config["boundaries"]["plate_partial"]
    field["temperature_K"] = [[round(v, 3) for v in row] for row in field["temperature_K"]]
    field["meta"] = {
        "made_by": "scripts/export_plate_field.py",
        "same_as": "GET /reference/plate/field?t=%g&case=partial&resolution=legacy" % t,
        "heated_band_m": [band["heated_y_min_m"], band["heated_y_max_m"]],
        "plate_m": [service.config["geometry"]["length"], service.config["geometry"]["width"]],
        "note": "Finite-difference reference (Babur's solver), not a PINN result; values rounded to 0.001 K",
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(field, separators=(",", ":")) + "\n", encoding="utf-8")
    return field


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--output", type=Path, default=OUT)
    args = p.parse_args()
    field = export(args.output)
    print(args.output, f"shape {field['shape']}", f"t = {field['time_s']} s", f"{args.output.stat().st_size / 1024:.0f} kB")


if __name__ == "__main__":
    main()
