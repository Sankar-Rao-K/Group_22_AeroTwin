# AeroTwin: final report (outline)

Group 22, Infotact internship, 10 Dec 2026 – 4 Jan 2027. Outline written by Pavan on 30 Dec; sections 1 and 4 drafted on 31 Dec. Each section has an
owner, who writes it by Sat 2 Jan. Results sections stay empty until the runs exist: no number goes in without the
run it came from.

## 1. Introduction (Pavan)

A gas-turbine blade sits in gas far hotter than its alloy can stand for long, so knowing how heat spreads into it
matters for its life. A *digital twin* is a computer model that mirrors such a part and can be updated from sensor
readings. AeroTwin builds the thermal core of one: the temperature T inside a heated part, over time.

The physics is the heat equation, ∂T/∂t = α∇²T, with α the thermal diffusivity. The usual way to solve it is a
numerical grid method. We do that too: it is our reference. The method we set out to test is a *physics-informed
neural network* (PINN): a neural network whose training loss contains the heat equation itself, so that it learns a
temperature field that obeys the physics without being shown the answer. Once trained, it gives the temperature at
any point and time directly, and the same machinery can work backwards: estimating an unknown material property from
a few temperature readings (the inverse problem).

We worked from simple to hard: a rod (1D), a plate heated along part of one edge (2D), and a blade with the shape
of a NACA 0012 aerofoil (3D). Everything is checked against the finite-difference reference, and a web dashboard shows
the reference, the training points and the stored training runs.

This report describes the physical model (section 2), the reference solver (3), the PINN method (4), the software
(5), the results (6), and what they do and don't show (7).

## 2. Physical model (Ritika)

- Material: INCONEL 718 at 21 °C from SMC-045 (k, ρ, c<sub>p</sub>, α), and the k(T) table showing k rising 1.69×
  over 300–800 K.
- Domains: rod, plate (full edge and partial band), blade (NACA 0012 at NASA CR-165608 size).
- Initial and boundary conditions: 300 K start, 1 s ramp to 800 K, cold edge, insulated edges.
- Assumptions and their limits: constant properties, no convection, the heated leading-edge strip as a choice.

## 3. Reference solver (Babur)

- Finite differences (FTCS), stability limit, validation.
- The aligned grid and the band-end junction; errors reported near and away from the ends.
- The grid study at the sensors (0.25 mm reference).

## 4. PINN method (Pavan)

**Network.** A fully connected network with 4 hidden layers of 64 units and tanh activations (`src/pinn/model.py`),
Xavier initialisation. The inputs (x, t for the rod; x, y, t for the plate; x, y, z, t for the blade) are scaled to
[−1, 1] first. tanh is smooth, so the second derivatives the heat equation needs exist everywhere.

**Initial condition built in.** The output is T = 300 K + 500 K · (t / t<sub>end</sub>) · N(x, t), where N is the
network. At t = 0 this is exactly 300 K, whatever the network does, so the initial condition needs no loss term.

**Loss.** Four parts, each a mean of squared values (`src/pinn/train.py`):

- *PDE residual* at collocation points inside the domain: ∂T/∂t − α∇²T, with the derivatives taken by automatic
  differentiation, not by a grid;
- *Dirichlet* error on the heated edge (the 1 s ramp to 800 K) and the cold edge;
- *Neumann* error on the insulated edges: the heat flux through them should be zero;
- *data* error, only when readings are given: the network against the readings at their points and times.

Total = 1 · PDE + 20 · Dirichlet + 1 · Neumann + 20 · data. The weights are modelling choices: without the factor
20, the network tends to fit the equation and neglect the boundary values. All temperatures inside the loss are scaled
as θ = (T − 300 K) / 500 K.

**Training.** Adam, 3000 steps by default, learning rate falling from 2 × 10⁻³ to 2 × 10⁻⁴; a fresh random batch of
points at every step, so the network can't memorise a fixed set. The device is picked automatically: the GPU if
PyTorch sees one, otherwise the CPU (`--device` in the scripts overrides it).

**Training points.** Ritika's point sets put extra points where the temperature changes fastest: near the heated band
and early in time ("band" focus), or in depth from the heated edge ("depth" focus). Heat travels only about
√(αt) ≈ 5.7 mm in 10 s, so uniform points would mostly sample plate that never warms.

**Evaluation.** The trained network is compared with Babur's finite-difference reference on his aligned grid: MAE,
RMSE, maximum error and relative L2 error, with the errors near the ends of the heated band reported separately
(the grid itself is least accurate there). A network stuck at 300 K already scores an RMSE of 48.6 K on that grid; a
trained network has to beat it clearly.

**Library cross-check.** The same plate problem is also set up in DeepXDE, a PINN library, with matching settings, to
check our own implementation against an independent one.

**Inverse problem.** For the inverse test, α is unknown: it becomes a trainable parameter (stored as log α so it
stays positive), starting from twice the configured value, and the data term ties the network to the synthetic sensor
readings. With temperature and insulated boundary conditions the temperatures depend on α alone, so readings can
identify α but not k on its own: k = α ρ c<sub>p</sub> only if ρ and c<sub>p</sub> are known. Because the readings
come from the same constant-property model the network assumes, a good result shows the method works (a twin
experiment), not INCONEL's real α at temperature.

## 5. Software (Shankar, Babur)

- Repository layout and the branch-per-person workflow; integration into `main`.
- API and run database; validation of stored runs.
- Dashboard: views, live data with fallback, what each view shows and doesn't.
- Tests: Python and dashboard, and how to run them.

## 6. Results (Pavan, with the runs from Shankar's laptop)

- Plate comparison: three set-ups, two seeds. Metrics against the aligned reference; loss curves.
- Inverse twin experiment: α recovered without noise and with 1 K noise.
- Hardware and run times (CPU or GPU).
- _(Empty until the runs exist.)_

## 7. Discussion and limitations (all)

- What the results do and don't show; the twin-experiment caveat.
- Brief items not done in full: CFD comparison (we compare with our own finite-difference reference), GPU (if no GPU
  was available).

## 8. Conclusion and future work (Pavan)

## References (Ritika collects)

- Special Metals Corporation, INCONEL alloy 718, publication SMC-045.
- NASA CR-165608 (blade dimensions).
- Libraries: PyTorch, DeepXDE, NumPy, SciPy, FastAPI, React, Three.js.

## Appendix: who did what (each person writes their own paragraph)
