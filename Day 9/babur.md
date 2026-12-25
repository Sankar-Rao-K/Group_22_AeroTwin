# Day 9 — Babur Reyan: reference comparison and validation

## Objective
Make the team's forward rod comparison repeatable, with the same coordinate ordering, temperature units and solver configuration. Include the plate comparison for the next day. The evaluation interface follows Pavan's existing `evaluate_rod` and `evaluate_plate` contract, with input validation, chunked prediction and configuration/reference fingerprints.

## Files
- `src/pinn/evaluation.py`: framework-independent numerical evaluation helpers, compatible with a model exposing predict(X) in kelvin. Compare against the current solver, not an independently generated temperature field.
- `scripts/validate_pinn_reference.py`: diagnostic baseline/oracle, or evaluate a prediction NPZ that supplies exactly matching reference axes.
- `tests/test_reference_evaluation.py`: direct metric, ordering, grid, shape, NaN and baseline tests.
- `reference_comparison_diagnostics.json`: measured synthetic diagnostics, explicitly not training metrics.

## Run
```bash
python -m scripts.validate_pinn_reference --case rod
python -m scripts.validate_pinn_reference --case plate
python -m unittest discover -s tests -p 'test_reference_evaluation.py' -v
# After a real prediction NPZ has been produced on the same grid:
python -m scripts.validate_pinn_reference --case rod --prediction results/rod_prediction.npz
```

The prediction NPZ must contain `x_m`, `time_s`, `prediction_K`, plus `y_m` for plate. Shape is (time,x) or (time,y,x). The rod defaults to 101 x nodes, the plate to 51 x and 26 y nodes. Predictions must be physical kelvin, not normalized theta.

## Evidence
| Synthetic comparator | Global RMSE (K) | Warmed-only RMSE (K) | Max error (K) |
| --- | ---: | ---: | ---: |
| exact reference, rod | 0 | 0 | 0 |
| constant 300 K, rod | 83.015 | 210.007 | 500 |
| exact reference, partial plate | 0 | 0 | 0 |
| constant 300 K, partial plate | 56.330 | 157.726 | 500 |

Warmed means reference > initial + 1 K; only 15.63% of rod values and 12.75% of plate values meet that criterion. Average error alone can hide large mistakes near the heated region. Relative L2 is computed on temperature rise; if the reference has no rise its value is null rather than misleadingly infinite. Seven unittest tests passed.

## Status and integration
Pavan's actual model training and checkpoint review remain separate. No PINN training or accuracy claim is made. Compare the shared evaluation file with his latest version before merging; preserve his training and checkpoint code.

## In my own words
_(Explain why warmed-only error is useful and how reference nodes are aligned with model inputs.)_
