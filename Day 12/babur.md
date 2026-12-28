# Day 12 — Aligned-grid plate evaluation

Prepared on 28 December 2026 from the Day 12 instructions (originally scheduled
22 December). This is a retrospective implementation, not a backdated work log.

## Implementation

The original 2 mm reference is retained for existing consumers. The new
`evaluate_plate_aligned` evaluates a duck-typed model on the 0.5 mm aligned
partial-heating reference (snapshots at 1, 2, 5 and 10 s), using the shared
material configuration. It reports full, warmed, final, near-junction and
away-junction errors. Near means less than 5 mm from either junction between
the heated and insulated left-edge segments. The solver time step is distinct
from the snapshot times. Configuration and reference fingerprints are included.

## Evidence

| Stand-in | RMSE (K) | Maximum absolute error (K) | Away RMSE (K) |
|---|---:|---:|---:|
| Reference oracle | 0 | 0 | 0 |
| Legacy 2 mm field | 3.399677 | 202.055395 | 1.748248 |
| Constant initial temperature | 48.644895 | 500 | 37.139760 |

These are deterministic comparison fixtures, not trained PINN scores. The
large legacy maximum is near a change in boundary type; reporting the entire
domain and the away region prevents averaging away that local discrepancy.
Seven new evaluation tests passed. The evidence JSON records the actual metrics.
