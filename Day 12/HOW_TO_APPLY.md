# Day 12 — Reproduce

From the repository root, after installing requirements:

```bash
python -m scripts.validate_aligned_evaluation --output "Day 12/aligned_evaluation_diagnostics.json"
python -m unittest discover -s tests -p test_aligned_evaluation.py -v
```

Use the existing trained model's `predict(X)` interface (columns x, y, t;
output in kelvin) with `src.pinn.evaluation.evaluate_plate_aligned(model, config)`.
The diagnostic compares stand-in fields only. Do not report those metrics as
trained-model results.
