# AeroTwin dashboard (Shankar)

React 19 + Vite + Three.js (react-three-fiber, drei). Shows the NACA blade in 3D with two views:

- **Temperature demo**: the blade coloured on a fixed 300–800 K scale from Babur's 1D rod profile, spread across
  the chord. It's a demo colouring, not a blade simulation.
- **Training points**: one seeded batch of the blade PINN's training points: interior, heated leading-edge strip,
  insulated side surface, and root and tip caps. These are positions, not temperatures.

```bash
npm install
npm run dev      # open the printed address (http://localhost:5173)
npm test         # colour-map and point-file checks (node --test)
npm run lint
npm run build
```

Data files (rebuilt from the repository root):

| File | Made by |
| --- | --- |
| `public/models/blade.stl`, `blade.json` | `python -m src.geometry.build_blade` |
| `public/data/profile_10s.csv`, `profile_metadata.json` | Babur's reference runner (`profile_10s.csv`) |
| `public/data/blade_points.json` | `python -m scripts.export_blade_points --seed 2026` |
