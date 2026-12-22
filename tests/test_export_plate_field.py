"""The dashboard's static plate file matches what the API would send (Shankar, 22 Dec 2026)."""
import json
from pathlib import Path

import numpy as np

from api.reference import ReferenceService
from scripts.export_plate_field import OUT, export


def test_export_matches_the_api_field(tmp_path):
    out = tmp_path / "plate.json"
    export(out)
    saved = json.loads(out.read_text())
    api = ReferenceService().plate_field(10.0, "partial", "legacy")
    assert saved["shape"] == api["shape"] == [26, 51]
    assert saved["array_order"] == ["y", "x"]
    assert np.max(np.abs(np.array(saved["temperature_K"]) - np.array(api["temperature_K"]))) <= 5e-4
    assert saved["meta"]["heated_band_m"] == [0.015, 0.035]


def test_committed_file_is_up_to_date():
    saved = json.loads(Path(OUT).read_text())
    fresh = ReferenceService().plate_field(saved["time_s"], "partial", "legacy")
    assert saved["config_sha256"] == fresh["config_sha256"]
    assert np.allclose(saved["temperature_K"], fresh["temperature_K"], atol=5e-4)
