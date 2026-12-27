# Day 5 — grid-refinement validation of the heating ramp

Babur Reyan | Week 1 | Day 5 deliverable (completed and tested on 21 December 2026)

This report uses the latest Day 5 instruction pack's 15 December directory, rather than the original Week 1 plan's 14 December date. The implementation and test results were produced with AI assistance; review the code and be ready to explain the derivation before mentor review.

## Work completed

- Added the thick-body ramp-and-hold analytical solution, nested grid comparisons, observed order, and separate production-grid error measurements without changing the Day 3 FTCS kernel.
- Ran four grids on the provisional fixture and on the supplied INCONEL 718 material-value override. Results at 1, 2, 5 and 10 seconds are in the JSON and validation document.
- Added the shared partial-boundary configuration preference to the 2D runner; existing proposal fallback remains available.
- Added 13 automated cases covering exact solution, independent quadrature, changed configuration, invalid coordinates, convergence, time alignment, production grid and boundary selection.

## Verification

| Check | Result |
|---|---:|
| Solver test suite | 35 passed (22 existing + 13 new) |
| Finest-grid max error: provisional fixture | 0.326904 K |
| Finest-grid max error: INCONEL override | 0.597761 K |
| Last exact convergence order: fixture | 1.996 |
| Last exact convergence order: INCONEL override | 1.936 |
| Production-grid maximum error: fixture | 1.881607 K |
| Production-grid maximum error: INCONEL override | 6.135920 K |

The default time steps align the sampling times and ramp end on all grids; the small r values are intentional. Numerical stability is necessary, not sufficient for accuracy. The refined results demonstrate near-second-order convergence on the tested 1D ramp; the coarse-grid orders and the original production-grid errors must not be hidden.

## Files and reproducibility

- [Validation method, tables and commands](../../solver_validation.md)
- [Provisional JSON](ramp_convergence_fixture.json) · [Plot](ramp_convergence_fixture.png)
- [INCONEL override JSON](ramp_convergence_inconel.json) · [Plot](ramp_convergence_inconel.png)
- [Validation implementation](../../../src/solver/validation.py) · [Tests](../../../tests/test_solver_validation.py)

## Handoff and next step

Pavan can use these numerical errors when assessing neural-network error against the reference. The shared configuration and grid modules are not yet merged into this branch; no production integration or mentor approval is claimed. Day 6 is reference-data exploration, not part of this contribution.
