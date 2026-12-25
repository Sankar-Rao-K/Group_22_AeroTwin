# Inverse problem: estimating α from sensor readings

Pavan, 25 Dec 2026. The Week 3 question, how the code answers it, and what a result could and couldn't show. No
inverse training has been run yet; the code is checked only with a few steps.

## The question

So far the PINN has been told α and learned the temperature T(x, y, t). The inverse problem turns that round: given
a few noisy temperatures inside the plate, can the PINN work out α at the same time as T?

## What can be estimated

The equation is ∂T/∂t = α ∇²T. The boundary conditions are:

- temperatures on the heated band and the cold edge
- zero heat flow on the insulated edges

None of them involves k on its own. So the temperature depends on α alone: doubling k and doubling ρc<sub>p</sub>
gives exactly the same temperatures. Readings can therefore give α, but not k. A k value follows only if ρ and
c<sub>p</sub> are taken as known: k = α ρ c<sub>p</sub>. The code reports it under that name
(`k_if_rho_cp_known_W_mK`).

## How the code does it

`src/pinn/inverse.py`, `scripts/run_inverse.py`:

- **α is a trainable parameter.** It is stored as log α, so it stays positive, and `train(learn_alpha=True)` updates
  it together with the network.
- **The loss** is the forward loss plus a data term: w_data · mean((θ − θ<sub>obs</sub>)²), with
  θ = (T − 300 K) / 500 K. The default w_data is 20, as in `TrainConfig`.
- **The starting guess is twice the configured α.** That's a choice: far enough away that getting back to the answer
  means something.
- **The network only sees the noisy readings** (`T_K`). The clean values in the file are for checking afterwards.
- **Readings** come from Babur's `scripts.make_sensor_readings` on Ritika's layout: six sensors, 20 readings each,
  σ = 1 K.

## What to check in a run

- **`alpha_history`:** does α settle, or is it still moving at the last step?
- **The data loss compared with the noise.** With σ = 1 K, the noise in θ is 1/500 = 0.002, so the data term (before
  weighting) can't usefully go much below 0.002² = 4 × 10⁻⁶. Far below that means the network is fitting the noise.
  Far above means it hasn't fitted the readings.
- **The other loss parts:** the boundary conditions must still be met. An α that fits the readings by breaking the
  heat equation isn't an answer.

A sensible order for the runs (training is the team's to do):

1. readings without noise (`make_sensor_readings --noise-K 0`), to see whether α comes back at all
2. σ = 1 K
3. a second seed

## What a result can't show

- **This is a twin experiment.** The readings come from the same constant-property model the PINN assumes, with α at
  21 °C. Recovering α shows the method works; it says nothing about INCONEL's real α at 300–800 K (Ritika's Day 13
  note: k rises by a factor of 1.69 over that range).
- **The readings carry some grid error of their own.** Babur's Day 15 check measures how much the sensor values
  change between grids.
- **One run is one sample.** As with the forward comparison, a second seed shows whether the answer holds.
