# AeroTwin

Physics-informed neural networks (PINNs) for predicting heat flow in a turbine blade, with a 3D web dashboard.
Infotact Solutions internship, Data Science and Machine Learning. Team: Pavan (lead), Ritika, Babur, Shankar.

## Folders

| Folder | What goes there | Owner |
| --- | --- | --- |
| `config/` | material and blade settings (one source of truth) | Ritika |
| `src/physics/` | config loading and checks, derived quantities | Ritika |
| `src/geometry/` | grids, node numbering, blade shape and mesh | Shankar, Ritika |
| `src/solver/` | finite-difference reference solver | Babur |
| `src/pinn/` | network, physics loss, training | Pavan |
| `src/sensors/` | mock sensors (Week 3) | Ritika, Babur |
| `api/` | backend and database | Babur |
| `dashboard/` | React + Three.js app | Shankar |
| `scripts/`, `notebooks/` | pipelines and analysis | all |
| `data/`, `models/`, `results/` | generated outputs | all |
| `docs/` | conventions, equations, daily logs | all |
| `tests/` | pytest tests | all |

## Setup

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1            # macOS/Linux: source .venv/bin/activate
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
python -m pytest
```

Rules for working together: `CONTRIBUTING.md`. Shared index and unit rules: `docs/conventions.md`.
