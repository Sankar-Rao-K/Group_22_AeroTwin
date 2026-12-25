# Boundary conditions

Ritika, 15 Dec 2026. The numbers come from `config/material_config.json` (blocks `conditions` and `boundaries`)
and `config/blade_spec.json`. If a number here and the config ever disagree, the config wins and this file is out
of date.

## 0. Common to every case

- **Initial temperature:** T = 300 K everywhere at t = 0.
- **Heating ramp:** ramp(t) = min(t / t_r, 1) with t_r = 1 s (`heating_ramp_seconds`). The hot boundary
  temperature is T_hot(t) = 300 + 500·ramp(t) K. It goes from 300 K to 800 K in the first second, then stays at
  800 K. It starts at the initial temperature, so there is no jump at t = 0.

Kinds of condition:

| Kind | Formula | Meaning |
| --- | --- | --- |
| fixed temperature (Dirichlet) | T = given value | the surface is held at that temperature |
| insulated (zero Neumann) | ∂T/∂n = 0 | no heat flows through the surface |
| convective (Robin), **not used in Week 1** | −k·∂T/∂n = h·(T − T_gas) | heat flow depends on the gas; needs h and T_gas |

n is the direction pointing out of the body.

## 1. Rod (1D), 0 ≤ x ≤ L = 0.1 m

| Boundary | Config key | Condition |
| --- | --- | --- |
| x = 0 | `conditions.left_boundary: heating_ramp` | T = T_hot(t) |
| x = L | `conditions.right_boundary: fixed_cold` | T = 300 K |

In Babur's `solve_1d`, the first node is set to T_hot(t) and the last node to 300 K after every time step.

## 2. Plate (2D), default case, 0 ≤ x ≤ 0.1 m, 0 ≤ y ≤ W = 0.05 m

| Edge | Config key | Condition |
| --- | --- | --- |
| x = 0 | `left_boundary: heating_ramp` | T = T_hot(t) along the whole edge |
| x = L | `right_boundary: fixed_cold` | T = 300 K |
| y = 0 | `bottom_boundary: insulated` | ∂T/∂y = 0 |
| y = W | `top_boundary: insulated` | ∂T/∂y = 0 |

Every row of the plate then sees the same conditions, so the answer is the rod's answer repeated in y. That makes it
a good check, but not a 2D problem. Corners: where a fixed-temperature edge meets an insulated one, the fixed
temperature wins, as in Babur's `step_2d`.

## 3. Plate, true 2D case

Only the middle of the hot edge is heated:

| Edge | Condition |
| --- | --- |
| x = 0, **0.015 m ≤ y ≤ 0.035 m** | T = T_hot(t) |
| x = 0, the rest (y < 0.015 m or y > 0.035 m) | ∂T/∂x = 0 (insulated) |
| x = L, y = 0, y = W | as in the default case |

Config: `boundaries.plate_partial`, with `heated_y_min_m = 0.015`, `heated_y_max_m = 0.035` and
`unheated_left_boundary = "insulated"`.

These are the limits Babur proposed on his branch (`config/partial_heating_proposal.json`, 13 Dec, waiting for my
approval). I've approved them as they are, with the same key names, so his `solve_2d(partial=...)` can read this
block directly.

- **Why 15–35 mm:** the band is centred on the 50 mm edge. The answer is then symmetric about y = 25 mm, which Babur's
  test checks. The band also stays clear of the corners, so the insulated part of the edge really matters.
- **On the 2 mm grid:** the heated nodes are y = 16, 18 … 34 mm. That is 10 nodes; each stands for 2 mm, so the
  band is 20 mm wide, as defined. The checker refuses a band that touches y = 0 or y = W, like Babur's code does.

## 4. Blade (3D), Week 1

Frame and size from `config/blade_spec.json`:

- x along the chord from the leading edge (chord c = 42.4 mm)
- y across the thickness
- z along the span from the root (span 62.8 mm)

| Surface | Config key `boundaries.blade.…` | Condition |
| --- | --- | --- |
| leading-edge strip: the airfoil surface with x ≤ 0.1·c (4.24 mm), whole span | `leading_edge: heating_ramp`, `hot_x_over_chord: 0.1` | T = T_hot(t) |
| rest of the airfoil surface | `other_surfaces: insulated` | ∂T/∂n = 0 |
| root, z = 0 | `root: insulated` | ∂T/∂n = 0 |
| tip, z = span | `tip: insulated` | ∂T/∂n = 0 |

- **Why the leading edge:** in a turbine, the hot gas meets the blade first at the leading edge, so the first demo
  heats the blade from the front.
- **Why 0.1·c:** this is **a modelling choice for the first demo, not a number from a source.** It's wide enough to
  show on the mesh (4.24 mm of a 42.4 mm chord). The checker only allows values up to 0.5·c.
- **What this leaves out:** a real blade gets hot gas on its whole surface (convection), is cooled from inside, and is
  held at the root by a cooler disk. None of that is in Week 1. With everything except the strip insulated, heat
  only flows in, so the blade warms up from the front over the 10 s.

## 5. Questions for the mentor

1. Should the blade use convective conditions in Week 2? If so, which h and T_gas, or which source should we take
   them from?
2. Is an insulated root acceptable for the first blade demo, or should it be held at 300 K?
3. Is a heated leading-edge strip of 0.1·c reasonable for the demo, or is there a preferred definition?

## 6. Where each definition is used

| Definition | Used in | Owner |
| --- | --- | --- |
| Sections 0–2 | `src/solver/solver_1d.py`, `src/solver/solver_2d.py` | Babur |
| Section 3 | `solve_2d(partial=config["boundaries"]["plate_partial"])` | Babur |
| Sections 0–4 | `docs/governing_equations.md`, section 2 | Pavan |
| Section 4 | Week 2 blade PINN; demo colouring on the mesh (Day 6) | Pavan, Shankar |
| All | `src/physics/config.py` (checks), `tests/test_boundaries.py` | Ritika |
