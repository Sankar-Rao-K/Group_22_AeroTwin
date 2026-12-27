"""Inspect seeded team PINN batches without importing torch or training a model."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from src.physics.config import load_blade_spec, load_config
from src.pinn.problems import Blade3D, PlatePartial2D, Rod1D, Sizes


def _digest(arrays):
    h = hashlib.sha256()
    for name, value in sorted(arrays.items()):
        arr = np.ascontiguousarray(value, dtype="<f8")
        h.update(f"{name}:{arr.shape}:".encode())
        h.update(arr.tobytes())
    return h.hexdigest()


def preview(case="plate", count=3000, seed=2026, *, config=None, blade_spec=None):
    """Return (JSON-ready summary, named arrays); no writes or training."""
    if case not in {"rod", "plate", "blade"}:
        raise ValueError("case must be rod, plate, or blade")
    if type(count) is not int or not 1 <= count <= 1_000_000:
        raise ValueError("count must be an integer between 1 and 1000000")
    if type(seed) is not int or seed < 0:
        raise ValueError("seed must be a non-negative integer")
    config = load_config() if config is None else config
    sizes = Sizes(pde=count, boundary=max(100, count // 5))
    if case == "blade":
        blade_spec = load_blade_spec() if blade_spec is None else blade_spec
        problem = Blade3D(config, blade_spec, sizes)
    else:
        problem = {"rod": Rod1D, "plate": PlatePartial2D}[case](config, sizes)
    batch = problem.batch(np.random.default_rng(seed))
    arrays = {"pde": batch["pde"], "dirichlet_points": batch["dirichlet"][0],
              "dirichlet_theta": np.asarray(batch["dirichlet"][1]).reshape(-1)}
    if "neumann" in batch:
        arrays.update(neumann_points=batch["neumann"][0], neumann_normals=batch["neumann"][1])
    dims = problem.spatial_dims + 1
    lo, hi = np.asarray(problem.lower), np.asarray(problem.upper)
    for key, points in arrays.items():
        if not np.isfinite(points).all():
            raise ValueError(f"{key} contains nonfinite values")
        if key == "pde" or key.endswith("_points"):
            if points.ndim != 2 or points.shape[1] != dims or not len(points):
                raise ValueError(f"{key} has invalid shape")
            if np.any(points < lo - 1e-12) or np.any(points > hi + 1e-12):
                raise ValueError(f"{key} exceeds configured domain")
    if arrays["pde"].shape != (count, dims):
        raise ValueError("PDE count mismatch")
    theta = arrays["dirichlet_theta"]
    if theta.shape != (len(arrays["dirichlet_points"]),) or np.any((theta < 0) | (theta > 1)):
        raise ValueError("invalid normalized Dirichlet targets")
    if "neumann_normals" in arrays:
        normals = arrays["neumann_normals"]
        if normals.shape != (len(arrays["neumann_points"]), dims - 1) or not np.allclose(
                np.linalg.norm(normals, axis=1), 1):
            raise ValueError("Neumann normals must be unit spatial vectors")
    depth = min(hi[0], .3 * hi[0] if case == "blade" else 4 * problem.length_scale)
    summary = {"case": problem.name, "seed": seed, "coordinate_order": ["x", "y", "z"][:dims-1] + ["t"],
               "coordinate_units": ["m"] * (dims-1) + ["s"],
               "pde_count": count, "boundary_count_requested": sizes.boundary,
               "domain_lower": lo.tolist(), "domain_upper": hi.tolist(),
               "arrays": {key: {"shape": list(value.shape), "min": value.min(axis=0).tolist(),
                                "max": value.max(axis=0).tolist()} for key, value in arrays.items()},
               "front_band_m": float(depth), "pde_fraction_in_front": float(np.mean(arrays["pde"][:, 0] <= depth)),
               "alpha_m2_s": float(problem.alpha),
               "config_sha256": hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest(),
               "batch_sha256": _digest(arrays), "training_run": False}
    if case == "blade":
        summary["blade_spec_sha256"] = hashlib.sha256(json.dumps(blade_spec,sort_keys=True).encode()).hexdigest()
    return summary, arrays


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--case", choices=["rod", "plate", "blade"], default="plate")
    p.add_argument("--count", type=int, default=3000)
    p.add_argument("--seed", type=int, default=2026)
    p.add_argument("--output", type=Path, help="Optional .npz; default prints JSON only")
    args = p.parse_args()
    try:
        summary, arrays = preview(args.case, args.count, args.seed)
        if args.output is not None:
            if args.output.suffix.lower() != ".npz":
                raise ValueError("--output must end in .npz")
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("wb") as f:
                np.savez_compressed(f, **arrays, metadata_json=np.asarray(json.dumps(summary)))
    except ValueError as exc:
        p.error(str(exc))
    print(json.dumps(summary, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
