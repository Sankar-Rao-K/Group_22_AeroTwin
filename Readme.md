# AeroTwin

A digital twin of heat flow in a gas-turbine blade, built by Group 22 during the Infotact Solutions internship
(started 10 Dec 2026). A physics-informed neural network (PINN) learns the temperature field from the heat equation.
A finite-difference solver provides the reference it is checked against, a small API serves both, and a 3D
dashboard shows the blade.

## Team

| Person | Branch | Looks after |
| --- | --- | --- |
| Pavan Sai Dharanikota (lead) | `D.Pavan-Sai` | governing equations, PyTorch network, training, DeepXDE comparison |
| Ritika | `Ritika.B` | material data, configuration, blade spec, boundary conditions, PINN training points, sensors & conductivity |
| Babur Reyan | `babur_reyan` | finite-difference reference solver, validation, API and database |
| Kandi Sankar Rao | `Sankar` | grids, blade mesh, training-point sampler, dashboard |

Everyone works on their own branch and commits every day. Work reaches `main` through pull requests that the team
lead reviews.

## What's where

| Folder | Contents |
| --- | --- |
| `config/` | `material_config.json` (INCONEL 718, boundary conditions), `blade_spec.json` (NACA 0012, chord 42.4 mm, span 62.8 mm, from NASA CR-165608) |
| `src/physics/` | config loader and checks, derived quantities (diffusivity, heated depth, ramp), temperature-dependent conductivity table (`conductivity.py`) |
| `src/geometry/` | grids, NACA profile, blade mesh, training-point samplers |
| `src/sensors/` | sensor layouts (`uniform_5x4`, `leading_edge_packed_20`), seeded Gaussian noise generation |
| `src/solver/` | finite-difference reference: rod (1D), plate (2D), stability rule, validation, plate grid refinement |
| `src/pinn/` | network, autograd derivatives, problems (training points), training loop, evaluation, DeepXDE version |
| `api/` | FastAPI service: reference profiles and plate maps, PINN run records (SQLite) |
| `dashboard/` | React + Three.js viewer: blade, temperature demo with time slider, training points |
| `scripts/` | command-line tools: reference generation, validation, training runs, mock sensors, inverse k benchmark, exports |
| `data/mock_sensors/` | 6 generated sensor CSVs (0%, 1%, 5% noise), `metadata.json`, `inverse_k_benchmark.json` |
| `docs/` | equations, conventions, boundary conditions, data contract, validation reports |
| `tests/` | Python tests (`python -m pytest`) |
| `Day N/` | daily logs |

## Run it

```bash
python -m pip install -r requirements.txt
python -m pytest                                  # Python tests (218 passed, 2 skipped)

python scripts/generate_mock_sensors.py           # Interpolate 2D reference CSV to 6 sensor datasets
python scripts/benchmark_inverse_k.py             # Evaluate inverse thermal conductivity (k)

uvicorn api.main:app --host 127.0.0.1 --port 8000 # API, docs at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

cd dashboard
npm install
npm test
npm run dev                                       # http://localhost:5173
