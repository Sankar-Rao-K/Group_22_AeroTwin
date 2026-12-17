# Governing equations

Pavan, 12 Dec 2026 (boundary section aligned with Ritika's `docs/boundary_conditions.md` on 15 Dec). Every number here comes from `config/material_config.json` (Ritika, Day 3).

## 1. The heat equation

Energy balance on a small piece of solid, plus Fourier's law (heat flows from hot to cold: q = −k ∇T), with constant
properties and no heat generated inside:

  ∂T/∂t = α ∇²T,  α = k / (ρ·cp)

| Dimension | Form |
| --- | --- |
| 1D (rod) | ∂T/∂t = α ∂²T/∂x² |
| 2D (plate) | ∂T/∂t = α (∂²T/∂x² + ∂²T/∂y²) |
| 3D (blade) | ∂T/∂t = α (∂²T/∂x² + ∂²T/∂y² + ∂²T/∂z²) |

With INCONEL 718 at 21 °C (k = 11.4 W/(m·K), ρ = 8190 kg/m³, cp = 435 J/(kg·K)): **α = 3.20 × 10⁻⁶ m²/s**.

**Assumptions:** constant properties (21 °C values, see Ritika's open question), no internal source, conduction
only. Fluid flow (Navier–Stokes) and thermal stress are not part of this equation.

## 2. Initial and boundary conditions

T = 300 K everywhere at t = 0. ramp(t) = min(t / 1 s, 1).

| Edge | Config key | Condition |
| --- | --- | --- |
| x = 0 | `left_boundary: heating_ramp` | T = 300 + 500·ramp(t) K |
| x = L = 0.1 m | `right_boundary: fixed_cold` | T = 300 K |
| y = 0, y = W = 0.05 m (plate) | `top_boundary`, `bottom_boundary: insulated` | ∂T/∂y = 0 |

The heated edge starts at 300 K, the same as the initial temperature, so there is no jump at t = 0.

**True 2D plate case** (`boundaries.plate_partial`): on x = 0, only 0.015 m ≤ y ≤ 0.035 m follows the ramp; the rest
of that edge is insulated (∂T/∂x = 0). The other three edges are as in the table.

**Blade, Week 1** (`boundaries.blade`, frame as in `config/blade_spec.json`):

| Surface | Condition |
| --- | --- |
| leading-edge strip, x ≤ 0.1·c, whole span | T = 300 + 500·ramp(t) K |
| rest of the airfoil surface, root (z = 0), tip (z = span) | ∂T/∂n = 0 (insulated) |

The 0.1·c strip is a modelling choice for the first demo, not a sourced number. Convective conditions
(−k ∂T/∂n = h (T − T_gas)) need h and T_gas, which are a mentor question. Full definitions, with the reasons:
`docs/boundary_conditions.md` (Ritika).

## 3. Non-dimensional form

Scales: length L, time L²/α, temperature rise ΔT = 500 K.

  x* = x/L, t* = α t / L², θ = (T − 300 K)/ΔT  →  ∂θ/∂t* = ∇*²θ

α disappears and every quantity is of order one, which is what a neural network needs. Over our 10 s run:

| Quantity | Value | Meaning |
| --- | --- | --- |
| α·t/L², rod (L = 0.1 m) | 0.0032 | heat is nowhere near the far end |
| α·t/W², plate width (0.05 m) | 0.0128 | the same across the plate |
| √(α·t) | 5.7 mm | typical spreading distance |
| depth of a 1 % rise | 20.6 mm | only about a fifth of the rod changes |

So most of the domain stays at 300 K and the action is in a thin layer near the heated edge. Training points
should be concentrated there (Week 2).

## 4. What the network will minimise (Week 2)

The network outputs θ(x, [y], [z], t). The residual at a point is

  R = ∂θ/∂t − α ∇²θ

with the derivatives taken by PyTorch autograd. Training makes R small at interior points, matches the boundary
conditions on the edges, and matches θ = 0 at t = 0. This week is only the definition; the loss and training come
in Week 2.

## 5. Checks

`tests/test_governing_equations.py` checks the numbers in this document against the config values, and checks
that the exact solution sin(πx/L)·exp(−α(π/L)²t) gives R ≈ 0 when the derivatives are taken by finite differences.

`tests/test_derivatives.py` (Day 5) does the same with the autograd helpers that the Week 2 loss will use, in float64:
the residual of the 1D solution, and of the 2D plate mode sin(πx/L)·cos(πy/W)·exp(−απ²(1/L² + 1/W²)t), stays
below 10⁻¹⁰ K/s.
