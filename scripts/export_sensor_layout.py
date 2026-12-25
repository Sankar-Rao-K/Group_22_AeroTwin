"""Export the mock sensor layout for the dashboard (Shankar, 25 Dec 2026).

    python -m scripts.export_sensor_layout

Copies Ritika's config/sensor_layout.json (sensor ids, positions, reading interval, noise level) into
dashboard/public/data/sensor_layout.json with a "meta" block saying where it came from, so the plate view can draw
the sensors without the API. Run it again whenever the layout changes; tests/test_export_sensor_layout.py fails if the
two files disagree.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "config" / "sensor_layout.json"
OUT = ROOT / "dashboard" / "public" / "data" / "sensor_layout.json"
KEYS = ("status", "plate_case", "units", "first_sample_s", "sample_interval_s", "noise_std_K", "sensors")


def export(source: Path = SOURCE, output: Path = OUT) -> dict:
    if not source.exists():
        raise SystemExit(f"{source.relative_to(ROOT) if source.is_relative_to(ROOT) else source} not found: "
                         "the layout is Ritika's config file and has to be on this branch first")
    layout = json.loads(source.read_text(encoding="utf-8"))
    missing = [k for k in KEYS if k not in layout]
    if missing:
        raise ValueError(f"layout lacks {missing}")
    data = {k: layout[k] for k in KEYS}
    data["meta"] = {"exported_from": "config/sensor_layout.json",
                    "note": "Mock sensors for the Week 3 inverse test. Synthetic, not measurements.",
                    "made_by": "python -m scripts.export_sensor_layout"}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return data


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--output", type=Path, default=OUT)
    data = export(output=p.parse_args().output)
    print(f"{len(data['sensors'])} sensors -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
