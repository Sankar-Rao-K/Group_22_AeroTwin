"""Export one seeded batch of blade training points for the dashboard (Shankar, 20 Dec 2026).

    python -m scripts.export_blade_points --seed 2026

Same proportions as the blade PINN case (src/pinn/problems.py, Blade3D): interior points with half packed
towards the leading edge, the heated leading-edge strip (x <= hot_x_over_chord * chord, Ritika's
boundaries block), the insulated rest of the side surface, and the root and tip caps.
Writes dashboard/public/data/blade_points.json in millimetres (blade frame).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from src.geometry import sampling
from src.physics.config import load_blade_spec, load_config

OUT = Path(__file__).resolve().parents[1] / "dashboard" / "public" / "data" / "blade_points.json"


def point_sets(config: dict, spec: dict, pde: int, boundary: int, seed: int) -> dict:
    rng = np.random.default_rng(seed)
    chord = float(spec["chord"])
    hot_x = float(config["boundaries"]["blade"]["hot_x_over_chord"]) * chord
    interior = sampling.blade_interior(spec, pde, rng, le_fraction=0.5)
    heated, _ = sampling.blade_side_surface(spec, boundary, rng, (0.0, hot_x))
    insulated, _ = sampling.blade_side_surface(spec, boundary, rng, (hot_x, chord))
    caps, _ = sampling.blade_caps(spec, boundary // 2, rng)
    return {"interior": interior, "heated_surface": heated, "insulated_surface": insulated, "caps": caps}, hot_x


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--pde", type=int, default=1500)
    p.add_argument("--boundary", type=int, default=300)
    p.add_argument("--seed", type=int, default=2026)
    p.add_argument("--output", type=Path, default=OUT)
    args = p.parse_args()
    config, spec = load_config(), load_blade_spec()
    sets, hot_x = point_sets(config, spec, args.pde, args.boundary, args.seed)
    data = {
        "meta": {"seed": args.seed, "units": "mm", "frame": spec["frame"],
                 "counts": {k: int(len(v)) for k, v in sets.items()},
                 "hot_x_mm": round(hot_x * 1000, 3),
                 "chord_mm": round(spec["chord"] * 1000, 3), "span_mm": round(spec["span"] * 1000, 3),
                 "note": "Training points for the blade PINN (one seeded batch), not temperatures"},
        "sets": {k: np.round(v * 1000, 3).tolist() for k, v in sets.items()},
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf-8")
    print(args.output, data["meta"]["counts"], f"{args.output.stat().st_size / 1024:.0f} kB")


if __name__ == "__main__":
    main()
