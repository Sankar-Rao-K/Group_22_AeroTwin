# Day 7 — Babur Reyan

Sourced-configuration regeneration, numerical reference verification and Week 1 handoff.

[Day 7 report and demo outline](../docs/daily/2026-12-16/babur.md) · [Solver README](../src/solver/README.md) · [Data contract](../docs/data_contract.md) · [Metadata](../data/metadata.json)

## Run from the repository root

```sh
python3 -m pip install numpy scipy matplotlib pytest
python3 -m pytest tests
python3 -m scripts.regenerate_reference
python3 -m scripts.regenerate_reference --verify-only
```

**Actual verification:** 42 tests passed; the three canonical fields contain 273,003 temperature values. Full NPZ data are not committed. The script regenerates these files in your local data directory; share the full arrays alongside their matching metadata if needed for Pavan's baseline.

The copied shared config, loader and grid module are unmodified team-owned source snapshots. The material values are sourced, but the boundary proposal and constant-property assumption remain open for team review. No 3D simulation, PINN training or team merge is claimed.
