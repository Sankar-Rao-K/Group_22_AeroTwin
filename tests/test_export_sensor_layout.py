"""Dashboard copy of the sensor layout (Shankar, 25 Dec 2026)."""
import json

import pytest

from scripts.export_sensor_layout import KEYS, OUT, SOURCE, export


def test_dashboard_file_is_a_labelled_layout():
    data = json.loads(OUT.read_text(encoding="utf-8"))
    assert set(KEYS) <= set(data) and data["meta"]["exported_from"] == "config/sensor_layout.json"
    assert "not measurements" in data["meta"]["note"]
    ids = [s["id"] for s in data["sensors"]]
    assert len(ids) == len(set(ids)) > 0
    assert all(0 < s["x_mm"] < 100 and 0 < s["y_mm"] < 50 for s in data["sensors"])


@pytest.mark.skipif(not SOURCE.exists(), reason="config/sensor_layout.json (Ritika) not on this branch yet")
def test_dashboard_file_matches_the_config(tmp_path):
    fresh = export(output=tmp_path / "layout.json")
    committed = json.loads(OUT.read_text(encoding="utf-8"))
    assert {k: committed[k] for k in KEYS} == {k: fresh[k] for k in KEYS}, "run python -m scripts.export_sensor_layout"


def test_missing_config_is_explained(tmp_path):
    with pytest.raises(SystemExit, match="Ritika"):
        export(source=tmp_path / "nope.json", output=tmp_path / "out.json")
