# Training runbook: the plate comparison

Pavan, 24 Dec 2026. What to run, what to check, and what to store. The full runs themselves haven't been done yet.

## 1. Run

```powershell
python -m pytest                                                     # green first
python -m scripts.compare_plate_runs --steps 6000 --seed 2026        # band, depth, DeepXDE; results in results/day12/
```

The settings are 6000 Adam steps, seed 2026 and the default network (4 × 64, tanh). All three variants use the same
settings, so the comparison is fair.

## 2. Check before believing anything

- **`results/day12/summary.md`**: one row per variant, nothing skipped. If depth or the aligned columns say
  "skipped", the branch is missing Ritika's or Babur's work.
- **Each `results/day12/<variant>.json` history**: did the total loss keep falling, or flatten early? Which part
  (pde, dirichlet, neumann) is still largest at the end?
- **Headline number**: the aligned RMSE *away from the band ends*. Near-end errors are reported, but part of them is
  the grid's limit (`Day 12/babur.md`).
- **Cold baseline**: a model stuck at 300 K scores 56.3 K RMSE on the 2 mm grid. A trained model must do clearly
  better than that.

## 3. Store

```powershell
uvicorn api.main:app                                   # in another window
python -m scripts.submit_runs results/day12 --dry-run
python -m scripts.submit_runs results/day12
```

The runs then appear in the dashboard's Runs view.

## 4. Report

- Put `results/day12/summary.md` into `docs/day12_plate_comparison.md`. Write down the commit ID the run was made
  from, and the seed.
- Don't commit `results/*.json` checkpoints, `*.pt` files or `results/aerotwin.db`.
- One run per variant is one sample, not a ranking. A second seed (for example 7) shows whether the order between
  variants holds.
