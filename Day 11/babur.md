# Day 11 — Babur Reyan: partial-plate grid alignment and refinement

Prepared 22 December 2026, based on the uploaded Day 10 branch tip
`8162aa3540afd72efa175301dc44d5c07a699077`. This is a new Day 11 package;
no Git commit or push has been performed.

## Problem found

The Day 7/Day 10 compatibility grid has 2 mm spacing. The configured hot
segment is 15–35 mm on the left edge, but the actual heated nodes lie
at 16,18,...,34 mm. Refining that grid changes how the mixed
Dirichlet/Neumann boundary is represented. It is unsafe to interpret
the coarse field as an exact PINN target.

## Implementation

- `src/solver/plate_refinement.py`: find uniform grid counts for which
  both boundary transitions lie exactly on y nodes. Reject cases that
  cannot be aligned within a bounded grid size. Reuse the established
  FTCS kernel, stability rule and shared configuration.
- Stream selected temperature snapshots rather than allocating every
  time step. The original full-history solver is unchanged.
- `scripts/validate_plate_refinement.py`: compare nested grids at matching
  physical coordinates and report all-node, warm-region and
  away-from-junction metrics. The latter excludes nodes within 5 mm
  Euclidean distance of either junction; full-domain errors remain visible.
- `scripts/export_aligned_plate.py`: export sampled, fine-grid NPZ fields
  and provenance JSON. The default is 0.5 mm, 0.00625 s solver step, with
  snapshots at 0, 1, 2, 5 and 10 s. These are numerical reference samples,
  not full histories or trained-model predictions.
- API: maintain the legacy response by default; add an explicit
  `resolution=aligned` option for the partial case using a 1 mm full
  history. Include grid policy, spacing, solver step and review status.

## Results

Current shared configuration: INCONEL 718, constant alpha approximately
3.199865e-6 m²/s, hot band 15–35 mm, 1 s heating ramp. The aligned grids:

| Spacing (mm) | Shape (y,x) | Step (s) | Hot band nodes |
| ---: | --- | ---: | ---: |
| 1 | 51 × 101 | 0.025 | 21 |
| 0.5 | 101 × 201 | 0.00625 | 41 |
| 0.25 | 201 × 401 | 0.0015625 | 81 |

All aligned grids have sum of diffusion numbers approximately 0.16.
The study compared the fields at 1, 2, 5 and 10 s on shared nodes.

| Comparison | Global max (K) | Global RMSE (K) | Away max (K) | Away RMSE (K) |
| --- | ---: | ---: | ---: | ---: |
| Legacy 2 mm vs aligned 1 mm | 82.619 | 3.657 | 16.045 | 1.030 |
| Aligned 1 mm vs 0.5 mm | 32.461 | 0.962 | 5.138 | 0.336 |
| Aligned 0.5 mm vs 0.25 mm | 27.095 | 0.484 | 2.528 | 0.157 |

See `plate_refinement.json` for the actual measured values, timestamps,
peak locations, grid metadata and warmed-region errors, and
`plate_refinement.png` for the comparison visual.

These are successive-grid differences, not errors against an exact
solution. Different comparisons use different sets of shared nodes;
the figures show a refinement trend, not a demonstrated convergence
order. The abrupt boundary junction remains locally mesh sensitive.
Use 0.5 mm snapshots as a candidate for further numerical/PINN review;
do not regard 1 mm API output as a final truth field. The 5 mm exclusion
is a diagnostic region chosen for this study, not a project acceptance
threshold. The source config remains a proposed simplified thermal case.

## Reproduce from the repository root

```bash
python -m pip install numpy scipy fastapi uvicorn httpx
python -m scripts.validate_plate_refinement --output "Day 11/plate_refinement.json"
python -m scripts.export_aligned_plate --output results/day11_plate_aligned.npz
python -m unittest discover -s tests -p 'test_plate_refinement.py' -v
python -m unittest discover -s tests -p 'test_preview_collocation.py' -v
python -m unittest discover -s tests -p 'test_reference_evaluation.py' -v
python -m unittest discover -s tests -p 'test_reference_api.py' -v
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

Open in the browser:

- http://127.0.0.1:8000/reference/plate/field?t=2 (old compatibility grid)
- http://127.0.0.1:8000/reference/plate/field?t=2&case=partial&resolution=aligned

The three old reference NPZ filenames and shapes have not changed.
Do not overwrite the Day 7 data or label these snapshots as an exact
reference. Keep generated NPZ and its run-specific sidecar in results/
locally; share them deliberately after review.

## Validation

Eight new tests and 20 Day 8–10 regression tests passed (28 total).
The full older pytest suite was not rerun in this environment; pytest
is unavailable. The three-level refinement study and export command
were executed successfully. No PINN training was performed.

## Remaining

Agree an accuracy tolerance and junction treatment with Ritika and Pavan,
then validate the trained 2D PINN at these aligned coordinates, including
warm and junction-adjacent errors. Day 12 will address real model results;
model inference, registry validation and end-to-end integration remain
separate tasks.

## In my own words

_(Explain the difference between the configured heated edge and its
discrete nodal representation, why aligning it matters, and why the
mixed boundary junction needs extra numerical attention.)_
