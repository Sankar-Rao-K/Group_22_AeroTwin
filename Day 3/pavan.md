# Day 3 (Sat 12 Dec 2026): Pavan

**Role:** team lead, governing equations and PINN
**Today:** the governing equations document (planned for Day 2 in my Day 1 notes, done today), and fixes to my branch

## What I did

`docs/governing_equations.md` fixes the equation the network has to obey:

- the heat equation in 1D, 2D and 3D, with α = k/(ρ·cp)
- the assumptions (constant properties, no internal source, conduction only)
- the initial and boundary conditions, using the same key names as Ritika's config
- the non-dimensional form
- the residual R = ∂θ/∂t − α∇²θ, which Week 2 turns into a loss

The numbers use Ritika's sourced INCONEL 718 values: α = 3.20 × 10⁻⁶ m²/s. Over 10 s that gives a Fourier number
of 0.0032 for the rod and 0.0128 across the plate. A 1 % temperature rise only reaches about 20.6 mm, so most of the
domain stays at 300 K. That matters for where we put training points in Week 2.

`tests/test_governing_equations.py` checks every number in the document. It also checks that the exact solution
sin(πx/L)·exp(−α(π/L)²t) satisfies the equation, using finite-difference derivatives.

Fixes to my branch:

- removed `README.md`, because it clashed with `Readme.md` on Windows; one merged `Readme.md` remains
- added `docs/conventions.md` and `.gitignore`, which were missing from my Day 2 upload

## Files

| File | Purpose |
| --- | --- |
| `docs/governing_equations.md` | the equation, conditions, non-dimensional form, residual |
| `tests/test_governing_equations.py` | checks the document's numbers and the exact solution |
| `Readme.md` | one readme (merged), replacing `README.md` |
| `docs/conventions.md`, `.gitignore` | re-added |

## How to check

```bash
python -m pytest
```

Expected: 14 passed (9 conventions + 5 equations).

## Open points

- The conventions still need a yes from Ritika, Babur and Shankar.
- Ritika's open question: 21 °C material values, a mid-range temperature, or k depending on T? I have to agree with
  Babur on her pull request.
- `main` is still empty. Everyone's branch needs to be merged once Ritika's folder structure is fixed.

## In my own words

_(Write this yourself: what the Fourier number 0.0032 tells you about the rod, and why the non-dimensional form
helps the network.)_

## Tomorrow (Day 4)

Basic PyTorch network: `TemperatureNet` with inputs scaled to [−1, 1] and output θ, plus tests for shapes, scaling,
gradients and seeding.
