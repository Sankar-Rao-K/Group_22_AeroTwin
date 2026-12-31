# Day 21 (Thu 31 Dec 2026): Pavan

**Role:** team lead, governing equations and PINN
**Today:** make the training runs plannable: pick the GPU when there is one, and measure how long the runs will take.
Draft my two report sections.

## CPU or GPU

The training loop has picked its device since Day 8: the GPU if PyTorch sees one, otherwise the CPU. The scripts gave
no way to choose, and the results didn't record what was used. Now:

- **`--device auto|cpu|cuda`** on `scripts/compare_plate_runs.py` and `scripts/run_inverse.py`. `auto` is the
  default.
- **Every result records its device** (`"device": "cpu"` or `"cuda:0"`). That covers our own PINN; DeepXDE
  manages its own device.

That's the brief's GPU item: the code uses a GPU where one exists, and each result says which hardware it came from.

## How long will the runs take?

`scripts/timing_run.py` trains the rod and the partial plate for 200 steps each, with the same settings as the full
runs. It prints:

- the seconds per step
- the projected minutes for 3000 and 6000 steps
- the device, the PyTorch version and the CPU thread count

The models it trains mean nothing: it's a stopwatch. Shankar runs it on his laptop before starting the full runs, so
we know whether 6000 steps fit in the time left.

`tests/test_timing_run.py`: 3 tests (the projection arithmetic, the device choice, a 3-step run on the CPU).

Checked with the scripts' own smoke modes (30 steps, output thrown away): the band set-up records `cpu`. The depth
set-up is skipped on my branch, because Ritika's point packing isn't on it yet; it runs once her work is on `main`.

## Report sections

In `docs/final_report.md`:

- **Section 1, Introduction:** the problem, digital twins, what a PINN is, the rod → plate → blade progression.
- **Section 4, PINN method:**
  - the network
  - the built-in initial condition
  - the four loss parts and their weights
  - training and devices, training points, evaluation
  - the DeepXDE cross-check
  - the inverse problem, with why only α is identifiable and the twin-experiment caveat

## Files

| File | What |
| --- | --- |
| `scripts/compare_plate_runs.py`, `scripts/run_inverse.py` | `--device`, device recorded |
| `scripts/timing_run.py`, `tests/test_timing_run.py` | new |
| `docs/final_report.md` | sections 1 and 4 |
| `Day 21/pavan.md` | this log |

## Next (Day 22)

- With Babur: storing inverse results through the API.
- `scripts/summarise_runs.py`: report tables and plots from the stored runs.

## In my own words

_(Write this yourself: why the timing run comes before the full runs, and what the device field in each result is
for.)_
