"""The ramp explains most of the benchmark's no-noise error (Ritika, 30 Dec 2026)."""
from scripts.benchmark_ramp_check import check
from src.physics.config import load_config


def test_shifting_by_half_the_ramp_shrinks_the_error():
    rows = check(load_config())["rows"]
    for layout in {r["layout"] for r in rows}:
        at_t, shifted = [r for r in rows if r["layout"] == layout]
        assert at_t["error_pct"] < -3                      # the benchmark's ~4 % low
        assert abs(shifted["error_pct"]) < abs(at_t["error_pct"]) / 2


def test_metadata_paths_work_on_every_system():
    import json
    from pathlib import Path
    meta = json.loads((Path(__file__).resolve().parents[1] / "data" / "mock_sensors" / "metadata.json").read_text(encoding="utf-8-sig"))
    assert all("\\" not in e["file"] and "\\" not in e["source"] for e in meta)
