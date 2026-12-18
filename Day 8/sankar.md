# Day 8 — Sankar: blade collocation geometry

## Goal
Supply geometry-aware sample points for the 3D blade case so the Week 2 physics residual and boundary losses can use valid blade coordinates.

## Work included
`src/geometry/sampling.py` generates points inside the NACA blade, samples the curved side with outward normals, samples root and tip caps, and includes an optional leading-edge focus. These are numerical training coordinates; no dashboard heatmap or trained 3D field is claimed.

## Next
Inspect a seeded blade batch with `scripts/preview_collocation.py --case blade`, then review the points against the simplified NACA shape and boundary definition.

## In my own words
_(Explain why the blade sampler needs both surface points and outward normals.)_
