# AeroTwin

A digital twin of heat flow in a gas-turbine blade, built by Group 22 during the Infotact Solutions internship
(started 10 Dec 2026). A physics-informed neural network (PINN) learns the temperature field from the heat equation.
A finite-difference solver provides the reference it is checked against, a small API serves both, and a 3D
dashboard shows the blade.

## Team

| Person | Branch | Looks after |
| --- | --- | --- |
| Pavan Sai Dharanikota (lead) | `D.Pavan-Sai` | governing equations, PyTorch network, training, DeepXDE comparison |
| Ritika | `Ritika.B` | material data, configuration, blade spec, boundary conditions, PINN training points |
| Babur Reyan | `babur_reyan` | finite-difference reference solver, validation, API and database |
| Kandi Sankar Rao | `Sankar` | grids, blade mesh, training-point sampler, dashboard |

Everyone works on their own branch and commits every day. Work reaches `main` through pull requests that the team
lead reviews.

## What's where

| Folder | Contents |
| --- | --- |
| `config/` | `material_config.json` (INCONEL 718, boundary conditions), `blade_spec.json` (NACA 0012, chord 42.4 mm, span 62.8 mm, from NASA CR-165608) |
| `src/physics/` | config loader and checks, derived quantities (diffusivity, heated depth, ramp) |
| `src/geometry/` | grids, NACA profile, blade mesh, training-point samplers |
| `src/solver/` | finite-difference reference: rod (1D), plate (2D), stability rule, validation, plate grid refinement |
| `src/pinn/` | network, autograd derivatives, problems (training points), training loop, evaluation, DeepXDE version |
| `api/` | FastAPI service: reference profiles and plate maps, PINN run records (SQLite) |
| `dashboard/` | React + Three.js viewer: blade, temperature demo with time slider, training points, plate heatmap |
| `scripts/` | command-line tools: reference generation, validation, training runs, exports |
| `docs/` | equations, conventions, boundary conditions, data contract, validation reports |
| `tests/` | Python tests (`python -m pytest`) |
| `Day N/` | daily logs |

## Run it

```bash
python -m pip install -r requirements.txt
python -m pytest                                  # Python tests

uvicorn api.main:app --host 127.0.0.1 --port 8000 # API, docs at http://127.0.0.1:8000/docs

cd dashboard
npm install
npm test
npm run dev                                       # http://localhost:5173
```

DeepXDE needs the PyTorch backend: see `docs/deepxde_setup.md`.

## The physics, in short

Transient heat conduction, ∂T/∂t = α∇²T, with constant INCONEL 718 properties at 21 °C (α = 3.20 × 10⁻⁶ m²/s).
The heated edge rises from 300 K to 800 K over 1 s and then holds; the far edge stays at 300 K. The cases are:

- a 0.1 m rod
- a 0.1 × 0.05 m plate, either heated along the whole edge or only from 15 to 35 mm (the true 2D case)
- the NACA 0012 blade, heated along a leading-edge strip

Details: `docs/governing_equations.md`, `docs/boundary_conditions.md`, `docs/conventions.md`.

## Where things stand (24 Dec 2026, end of Week 2)

- **On `main`** (pull request #2, merged 24 Dec): everyone's Days 1–11. Days 12–14 are on the four branches and come
  into `main` with the next integration pull request.
- Reference solver validated:
  - the rod converges at second order
  - for the partly heated plate, the edges of the heated band need a finer, aligned grid (`Day 11/babur.md`)
  - errors are scored separately near and away from the band ends (`Day 12/babur.md`)
- PINN training loop, evaluation, DeepXDE version, a three-way plate comparison script and the training-point audits
  are in place and tested
- **Training runs are still to do**, so no PINN accuracy numbers are claimed yet. When there are results,
  `scripts/submit_runs.py` stores them through the API and the dashboard's Runs view lists them.
- Frontend, API and database work together: four dashboard views, reference data and stored runs from the API,
  SQLite behind it. To show it in a review, follow `docs/mid_review_demo.md`.
- Material question measured, not decided: INCONEL 718's conductivity rises by a factor of 1.69 over 300–800 K
  (SMC-045 Table 5). See `docs/conductivity_vs_temperature.md` (Ritika, Day 13).

Known simplifications:

- constant 21 °C material values over a 300–800 K range
- a symmetric NACA section of constant chord
- a heated strip of 0.1 × chord chosen for the demo, not taken from a source
