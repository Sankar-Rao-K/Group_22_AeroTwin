"""Export synthetic sensor CSVs using the aligned 0.25 mm reference."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

from src.physics.config import load_config
from src.sensors.readings import COLUMNS, generate_readings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config",type=Path)
    parser.add_argument("--layout",type=Path,default=Path("Day 15/example_sensor_layout.json"))
    parser.add_argument("--seed",type=int,default=2026)
    parser.add_argument("--noise-std-K",type=float)
    parser.add_argument("--output",type=Path,default=Path("Day 15/example_sensor_readings.csv"))
    parser.add_argument("--diagnostics",type=Path,default=Path("Day 15/sensor_readings_diagnostics.json"))
    parser.add_argument("--check",action="store_true",help="compare 2, 1, 0.5 mm grids with 0.25 mm")
    args = parser.parse_args()
    config = load_config(args.config) if args.config else load_config()
    layout = json.loads(args.layout.read_text())
    rows, meta = generate_readings(config,layout,seed=args.seed,noise_std_K=args.noise_std_K,check=args.check)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=COLUMNS,lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    meta["csv_sha256"]=hashlib.sha256(args.output.read_bytes()).hexdigest()
    args.diagnostics.parent.mkdir(parents=True,exist_ok=True)
    args.diagnostics.write_text(json.dumps(meta,indent=2,allow_nan=False)+"\n")
    print(f"{len(rows)} synthetic readings written; noise sigma={meta['noise_std_K']} K")
    for name, m in meta.get("grid_discrepancies",{}).items():
        print(f"{name}: maximum discrepancy {m['max_abs_K']:.3f} K, RMSE {m['rmse_K']:.3f} K")


if __name__ == "__main__":
    main()
