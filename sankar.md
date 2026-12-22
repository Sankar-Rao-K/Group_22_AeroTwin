# Day 6: fixed-scale temperature colour demo

## Objective

Show how the existing blade mesh can be coloured using the project’s 1D reference temperature profile, with a readable and fixed 300–800 K Inferno-style legend.

## Method

The browser reads `dashboard/public/data/profile_10s.csv`, a profile copied from Babur’s Day 5 reference output. `dashboard/src/colormap.js` parses the verified `x_m,temperature_K` columns, clamps temperatures to 300–800 K, and linearly interpolates profile values. `BladeModel.jsx` reads the STL as a non-indexed geometry and assigns a vertex colour based on each vertex’s local chordwise x coordinate. The legend identifies the source profile and states that this is a demo colouring, not a blade simulation.

The bundled metadata deliberately says `fixture_mode: true` and records alpha = 4.878e-6 m²/s, matching the supplied profile metadata. The mapping spreads the 1D rod profile across the blade chord for visualization only; it does not solve 3D heat transfer or map a physical blade temperature field.

## Deliverables

- Fixed-scale colour conversion and CSV parsing in `dashboard/src/colormap.js`.
- Vertex colours in `dashboard/src/BladeModel.jsx`.
- A legend with 300 K, 550 K, and 800 K ticks in `dashboard/src/Legend.jsx`.
- App integration, source labels, and profile fixture in `dashboard/src/App.jsx` and `dashboard/public/data/`.
- Four endpoint, clamp, parse, and interpolation checks in `dashboard/src/colormap.test.js`.

## Validation and acceptance

Run `node --test src/colormap.test.js` from `dashboard/`; all four checks should pass. The colour scale must remain fixed at 300–800 K, values outside that interval must clamp, and the legend must show the three agreed tick values. The page must visibly label the output “Demo colouring, not a blade simulation” and report fixture mode.

A production build was not run in this environment because the isolated branch checkout has no installed Node dependencies and the package registry could not be reached. The existing mesh load and browser appearance should be checked after dependencies are installed and the dashboard is started.

## Files changed

`dashboard/src/App.jsx`, `dashboard/src/BladeModel.jsx`, `dashboard/src/Legend.jsx`, `dashboard/src/colormap.js`, `dashboard/src/colormap.test.js`, `dashboard/src/index.css`, `dashboard/package.json`, `dashboard/public/data/profile_10s.csv`, and `dashboard/public/data/profile_metadata.json`.

## In my own words

_(After opening the demo, explain what the colours communicate and why this is only a visualization of a 1D profile.)_
