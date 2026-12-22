# Day 2 — Data contract and stability rule

Prepared on 12 December 2026 for the Day 2 deliverable; not a backdated commit.

- Done: drafted data contract and implemented the 1D/2D/3D FTCS stability bound with safety factor.
- Files: docs/data_contract.md, src/solver/stability.py, tests/test_stability.py.
- Check: `python -m pytest tests/test_stability.py`.
- Local results: 8 stability tests passed; theoretical limits 0.410, 0.205 and 0.136667 seconds on the historical provisional configuration.
- Key takeaway to review: keep physical coordinates in SI units, x fastest in stored arrays, and reduce dt as spacing decreases.
- Blockers: Pavan and Shankar must approve the contract; shared config and grids not yet merged to main.
- Next: implement the config-driven 1D solver and export reference data.
