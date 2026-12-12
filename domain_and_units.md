# Domain and units

Ritika, 11 Dec 2026. Follows docs/conventions.md (proposed, to be confirmed by all four). All code works in SI units; the dashboard may show mm.

## Domains

| Case | Extent | Grid used so far |
| --- | --- | --- |
| Rod (1D) | 0 ≤ x ≤ 0.1 m | 51 points, 2 mm apart |
| Plate (2D) | 0 ≤ x ≤ 0.1 m, 0 ≤ y ≤ 0.05 m | 51 × 26 points, 2 mm apart |
| Blade (3D) | box around the blade; size fixed on Day 4 with the blade spec | – |
| Time | 0 ≤ t ≤ 10 s | steps of at most 0.1 s |

## Boundary types (in the config)

| Key | Value | Meaning |
| --- | --- | --- |
| `left_boundary` | `heating_ramp` | x = 0 goes from 300 K to 800 K over 1 s, then stays at 800 K |
| `right_boundary` | `fixed_cold` | x = L held at 300 K |
| `top_boundary` | `insulated` | y = W: no heat flow |
| `bottom_boundary` | `insulated` | y = 0: no heat flow |

These are the only types the solver supports right now; the config check rejects anything else.

## Blade frame (proposed in docs/conventions.md)

* x along the chord, starting at the leading edge
* y across the thickness (0 on the centre line)
* z along the span, starting at the root

The blade's size and shape come later (Day 4, `config/blade_spec.json`), from the mentor or from cited values.

## Symbols and units

| Symbol | Meaning | Unit |
| --- | --- | --- |
| T | temperature | K |
| t | time | s |
| x, y, z | position | m |
| k | thermal conductivity | W/(m·K) |
| ρ | density | kg/m³ |
| cp | specific heat capacity | J/(kg·K) |
| α = k/(ρ·cp) | thermal diffusivity | m²/s |
| T₀ | initial temperature | K |
| T_h | hot boundary temperature | K |

## The config file

`config/material_config.json` holds every number above. `src/physics/config.py` loads it and refuses
anything impossible (negative density, hot side colder than the start, and so on). The material values are
still provisional with no source. Day 3 replaces them with cited values (see `docs/material_candidates.md`).
