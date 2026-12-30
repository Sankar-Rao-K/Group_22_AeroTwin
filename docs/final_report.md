# AeroTwin: final report (outline)

Group 22, Infotact internship, 10 Dec 2026 – 4 Jan 2027. Outline written by Pavan on 30 Dec. Each section has an
owner, who writes it by Sat 2 Jan. Results sections stay empty until the runs exist: no number goes in without the
run it came from.

## 1. Introduction (Pavan)

- The problem: heat flow in a gas-turbine blade, and why a digital twin helps.
- What a physics-informed neural network is, and what we set out to show.
- What is in this report.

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

- Network, the built-in initial condition, loss terms and weights, sampling, optimiser and schedule.
- Training points: band and depth focus (with Ritika).
- DeepXDE as a library cross-check.
- Inverse problem: α as a trainable parameter, why only α (not k) can be identified.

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
