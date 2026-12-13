# Day 4 (Sun 13 Dec 2026): Pavan

**Role:** team lead, governing equations and PINN
**Today:** the basic PyTorch network, plus the two branch fixes that didn't make it into my Day 3 upload

## What I did

**`TemperatureNet`** (`src/pinn/model.py`) is the network that will learn the temperature field in Week 2:

- it takes 2, 3 or 4 inputs, (x, t), (x, y, t) or (x, y, z, t), with time last as in the conventions
- hidden layers are configurable, 4 × 64 by default, with tanh and Xavier initialisation. Tanh is smooth, so the
  second derivatives in the heat equation are not zero (with ReLU they would be zero almost everywhere)
- each input is scaled to [−1, 1] inside the network from the domain bounds. My Week 1 plan said [0, 1], but our
  conventions say [−1, 1], so I followed the conventions; tanh is centred on 0, which suits [−1, 1]
- the network outputs θ, and `forward` turns it into kelvin with T = 300 + 500·θ
- the output is multiplied by the scaled time, so T = 300 K exactly at t = 0 and the initial condition never needs
  a loss term
- `TemperatureNet.for_case(config, "rod" | "plate")` takes the bounds and temperatures from the config, and
  `predict()` runs large numpy arrays in batches

It is untrained: the numbers it gives today mean nothing, only the shapes and units do.

**Tests** (`tests/test_model.py`, 13 tests):

- output shape (N, 1) for 2, 3 and 4 inputs; the 4-input case uses the box around Ritika's blade
- domain corners scale to −1 and 1; bounds come from the config
- T = 300 K at t = 0
- gradients reach every parameter; the second derivative is non-zero
- the same seed gives the same network; a wrong input width raises an error
- 10,000 points take well under a second on CPU

**Branch fixes.** My Day 3 log said I had removed `README.md` and added `.gitignore`. The upload only contained four
files, so neither happened, and the merged `Readme.md` wasn't uploaded either. This commit does all three.

## Files

| File | Purpose |
| --- | --- |
| `src/pinn/model.py` | `TemperatureNet` |
| `tests/test_model.py` | 13 tests |
| `Readme.md` | merged readme (from Day 3) |
| `.gitignore` | from Day 3 |
| `README.md` | deleted (clashes with `Readme.md` on Windows) |

## How to check

```bash
python -m pytest
```

Expected: 27 passed (9 conventions + 5 equations + 13 network).

## Open points

- The conventions still need a yes from Ritika, Babur and Shankar.
- The material temperature question (21 °C values, mid-range values, or k depending on T) is still open between me
  and Babur.
- `main` is still empty. Merging can start once Ritika's and Babur's catch-up commits are in.
- Not yet tested: a clean `pip install -r requirements.txt`, including DeepXDE with the PyTorch backend.

## In my own words

_(Write this yourself: why the output is multiplied by the scaled time, and why tanh instead of ReLU.)_

## Tomorrow (Day 5)

Autograd derivative helpers, `gradient` and `second_derivative`, checked on sin(x), x³ and the exact heat solution
(residual below 1e−10 in float64).
