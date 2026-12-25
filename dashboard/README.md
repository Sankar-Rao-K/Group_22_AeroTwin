# AeroTwin dashboard (Shankar)

React 19 + Vite + Three.js (react-three-fiber, drei). Four views:

- **Temperature demo**: the blade coloured on a fixed 300–800 K scale from Babur's 1D rod profile, spread across
  the chord. It's a demo colouring, not a blade simulation.
- **Training points**: one seeded batch of the blade PINN's training points: interior, heated leading-edge strip,
  insulated side surface, and root and tip caps. These are positions, not temperatures.
- **Plate (2D)** (Day 12): Babur's finite-difference field for the 0.1 × 0.05 m plate as a flat heatmap, on the same
  300–800 K scale. With the API running you can pick the time, partial or full-edge heating, and his 2 mm or aligned
  grid. Without it, the static 10 s file is shown.

- **Runs** (Day 13): PINN training runs stored in the API's database (`GET /runs/pinn`), with RMSE, the
  aligned-grid error away from the band ends, maximum error, steps and seed, sortable, with a small bar chart. Smoke
  runs are greyed out and flagged. Runs get there with Pavan's `python -m scripts.submit_runs`.

Both the temperature demo and the plate view ask Babur's API first (`http://127.0.0.1:8000`, change it with
`VITE_API_URL`) and fall back to the files in `public/data/` if it doesn't answer within 1.5 s. The API only accepts
requests from port 5173, so use the dev server's default port.

```bash
npm install
npm run dev      # open the printed address (http://localhost:5173)
npm test         # colour map, point file, rod-profile, plate and runs loaders (node --test)
npm run lint
npm run build
```

Data files (rebuilt from the repository root):

| File | Made by |
| --- | --- |
| `public/models/blade.stl`, `blade.json` | `python -m src.geometry.build_blade` |
| `public/data/profile_10s.csv`, `profile_metadata.json` | Babur's reference runner (`profile_10s.csv`) |
| `public/data/blade_points.json` | `python -m scripts.export_blade_points --seed 2026` |
| `public/data/plate_partial_10s.json` | `python -m scripts.export_plate_field` (same code as the API's plate endpoint) |
| `public/data/sensor_layout.json` | `python -m scripts.export_sensor_layout` (copy of Ritika's `config/sensor_layout.json`) |
