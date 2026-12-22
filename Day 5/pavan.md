# Day 5 (Tue 15 Dec 2026): Pavan

**Role:** team lead, governing equations and PINN
**Today:** autograd derivative helpers, checked against exact answers, plus the branch fixes that keep slipping

## What I did

**Derivative helpers** (`src/pinn/derivatives.py`). The Week 2 physics loss needs ∂T/∂t and ∂²T/∂x² of the network
output with respect to its inputs. PyTorch can do this with `torch.autograd.grad`:

- `gradient(u, X)` gives all first derivatives at once, shape (N, d), one column per input
- `second_derivative(u, X, dim)` differentiates one column of that again, shape (N, 1)
- `heat_residual(u, X, alpha)` gives ∂u/∂t − α·(sum of the second space derivatives). Time is the last column, as
  in the conventions

All three keep the graph (`create_graph=True`), because next week the residual itself has to be differentiated with
respect to the network weights. If `X` was created without `requires_grad=True`, they stop with a clear message
instead of a confusing autograd error.

**Tests** (`tests/test_derivatives.py`, 11 tests, float64):

| Check | Expected | Tolerance |
| --- | --- | --- |
| sin(x) | cos(x), then −sin(x) | 1e−14 |
| x³ | 3x², then 6x | 1e−12 |
| sin(x)·y² + t³, each column on its own | known partial derivatives | 1e−12 |
| exact rod solution 300 + 500·sin(πx/L)·exp(−α(π/L)²t) | residual 0 | below 1e−10 |
| Babur's exact 2D plate mode | residual 0 | below 1e−10 |
| the rod solution with the decay rate doubled (not a solution) | residual large | above 1e−3 |
| untrained Day 4 network, float32 and float64 | shapes (N, 3) and (N, 1), finite, trainable | – |

The exact-solution tests run for α from Ritika's INCONEL 718 values and for the old Day 2 values. The residual
was about 1e−15 in both cases. The "wrong solution" test is there so the exact-solution test can't pass by
accident, for example if the residual always came out zero.

The network values in the last test mean nothing until training. The test only shows that the helpers run on it and
that the residual can be trained on.

**Equations doc.** Section 2 of `docs/governing_equations.md` now has the true 2D plate case and the Week 1 blade
conditions, following Ritika's `docs/boundary_conditions.md`. Section 5 mentions the autograd check.

**Correction to the repository cleanup status.** The Day 5 pack included a deletion for `README.md` and additions
for `.gitignore` and `Readme.md`, but those root-file changes did not land on the branch. At the end of Day 5,
both readmes were still present and `.gitignore` was still missing. This Day 6 pack applies the cleanup and
updates this note so the history matches the branch state.

## Files

| File | Purpose |
| --- | --- |
| `src/pinn/derivatives.py` | `gradient`, `second_derivative`, `heat_residual` |
| `tests/test_derivatives.py` | 11 tests |
| `docs/governing_equations.md` | boundary section aligned with Ritika; autograd check noted |
| `Day 4/pavan.md` | corrected the branch-fix paragraph |
| `Readme.md`, `.gitignore` | added |
| `README.md` | deleted |

## How to check

```bash
python -m pytest
```

Expected: 38 passed (9 conventions + 5 equations + 13 network + 11 derivatives).

## Open points

- `docs/boundary_conditions.md` is on Ritika's branch, not mine, so the link works after the merge. Ritika has
  three commits to catch up on first.
- The conventions still need a yes from Ritika, Babur and Shankar.
- The material temperature question is still open between me and Babur.
- Still not tested: a clean `pip install -r requirements.txt` with DeepXDE on the PyTorch backend.
- Week 2 needs someone to own the collocation-point script (where the training points go). Most of them should sit
  in the first 20 mm next to the heated edge.

## In my own words

_(Write this yourself: why `grad_outputs=ones` gives the derivative at every point, and why the "wrong solution" test
matters.)_

## Tomorrow (Day 6)

Data-only baseline: train `TemperatureNet` on Babur's `reference_1d.npz` with 20% of the time levels held out, and
report the test RMSE and maximum error in kelvin.
