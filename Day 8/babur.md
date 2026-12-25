# Day 8 — Babur Reyan: reproducible collocation inspection

## Objective
Prepare the Day 8 forward PINN workflow for numerical inspection without running training. This follows the team's Day 8 integration note: Babur owns `scripts/preview_collocation.py`.

## Work
- Preview rod (x,t), plate (x,y,t) and NACA blade (x,y,z,t) batches.
- Check dimensions, domain bounds, finite values, normalized prescribed-temperature targets and unit spatial Neumann normals.
- Report seeded point counts, physical bounds, front-band coverage and SHA-256 fingerprints of the configuration and point arrays.
- Optional NPZ export only when `--output` is passed; by default nothing is written.

The supplied shared dependencies are snapshots of Ritika's `Ritika.B` and Sankar's `Sankar` branches, not new implementations by Babur. The Day 10 blade-thickness-code fix from Ritika is included because it is needed for the blade preview. Two small local integration adjustments in `src/pinn/problems.py` were made: the conservative NACA y envelope uses 0.501 times nominal thickness (actual maximum is slightly above 0.5), and ramp-focused times are clipped to the configured duration. These need to be reviewed against any newer team files before copying.

## Run from the repository root
```bash
python -m scripts.preview_collocation --case rod --count 3000 --seed 2026
python -m scripts.preview_collocation --case plate --count 3000 --seed 2026
python -m scripts.preview_collocation --case blade --count 3000 --seed 2026
python -m scripts.preview_collocation --case plate --count 3000 --seed 2026 --output results/day8_plate_points.npz
python -m unittest discover -s tests -p 'test_preview_collocation.py' -v
```

## Evidence (current INCONEL configuration, 3000 PDE points, seed 2026)

| Case | PDE shape | Dirichlet points | Neumann points | Front-band fraction |
| --- | --- | ---: | ---: | ---: |
| rod | 3000 × 2 | 750 | not applicable | 60.4% |
| partial plate | 3000 × 3 | 750 | 1200 | 60.4% |
| blade | 3000 × 4 | 600 | 900 | 67.6% |

The rod/plate front band is min(L,4 sqrt(alpha × duration)); the blade uses 30% of chord, so fractions are not directly comparable. See `collocation_summary.json` for exact metadata. Five unittest tests passed, covering reproducibility, boundaries, blade geometry, optional file writing and invalid inputs.

## Status
No PyTorch or DeepXDE run performed. The preview validates numerical sample structure; it does not establish loss convergence or model accuracy.

## In my own words
_(Explain why fixed seeds, unit normals and sampling near the heated boundary matter.)_
