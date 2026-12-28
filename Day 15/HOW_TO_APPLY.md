# Day 15 — Reproduce

```bash
python -m scripts.generate_sensor_readings --check
python -m unittest discover -s tests -p test_sensor_readings.py -v
```

The default output is `Day 15/example_sensor_readings.csv` with matching
diagnostics and a provisional example layout. It does not alter a teammate's
canonical configuration or sensor dataset.

To use an approved layout once merged, pass `--layout path/to/sensor_layout.json`
and choose new `--output` and `--diagnostics` paths. Use
`--noise-std-K 0` for noise-free synthetic readings, or `--seed 2026`
for repeatability. Layout positions are in mm; the exported CSV is in m, s, K.
The generator uses the current shared material configuration.
