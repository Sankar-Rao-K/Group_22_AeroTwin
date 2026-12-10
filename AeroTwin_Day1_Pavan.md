# Governing Equation, Coordinates, and Indexing

**Pavan Sai Dharanikota**  
**AeroTwin | Week 1, Day 1 | 10 December 2026**  
**Focus:** Heat equation, neural-network inputs, and how solver data is indexed

## Why I worked on this

Before we can train or evaluate a physics-informed neural network, we need to agree on two basics: the heat equation the model is meant to satisfy, and the way each location in space and time maps to a row in the solver's data. If those conventions differ between the model and the reference solver, we could end up comparing the wrong values without realizing it.

This note records the governing equation and the coordinate and indexing conventions used in the Day 1 work.

## 1. Heat-conduction model

For a solid with constant material properties and no internal heat source, temperature changes according to the diffusion equation:

```text
∂T/∂t = α ∇²T
α = k / (ρ cp)
```

Here, `T(x, y, z, t)` is temperature, `t` is time, and `α` is thermal diffusivity. Diffusivity describes how quickly a temperature change spreads through a material. It is calculated from thermal conductivity `k`, density `ρ`, and specific heat capacity `cp`.

The dimensional forms used for the simplified cases are:

- **1D rod:** `∂T/∂t = α ∂²T/∂x²`
- **2D plate:** `∂T/∂t = α (∂²T/∂x² + ∂²T/∂y²)`
- **3D body:** `∂T/∂t = α (∂²T/∂x² + ∂²T/∂y² + ∂²T/∂z²)`

The model's physics residual is `∂T/∂t - α∇²T`. A network that satisfies the equation should have a small residual at the points being evaluated. This is a conduction-only model: it does not include fluid flow, convection, or internal heat generation. In particular, it does not model the Navier-Stokes equations.

### Assumptions and boundary conditions in the reviewed setup

The Day 1 note describes the following simplified setup:

- Material properties are treated as constant, although real alloys can change with temperature.
- There is no internal heat source and no fluid flow.
- The plate begins uniformly at `300 K`.
- At `x = 0`, temperature rises linearly from `300 K` to `800 K` over one second, then stays at `800 K`.
- At `x = L = 0.1 m`, temperature is fixed at `300 K`.
- The top and bottom edges, `y = 0` and `y = W = 0.05 m`, are insulated, so `∂T/∂y = 0` there.

The note gives provisional material values of `k = 20 W/(m·K)`, `ρ = 8200 kg/m³`, and `cp = 500 J/(kg·K)`. These give `α = 4.878 × 10⁻⁶ m²/s`. Treat these as setup values, not as confirmed properties for a specific turbine-blade alloy.

## 2. Coordinates and array indices

The PINN takes physical coordinates as its inputs. For a 2D transient problem, those inputs are `(x, y, t)`; for a 1D transient problem, they are `(x, t)`. Positions are measured in metres and time in seconds.

The numerical solver stores its temperature field in an array indexed by `(n, j, i)`, where `n` is the time step, `j` is the row along `y`, and `i` is the column along `x`. The corresponding coordinates are:

```text
t_n = n · Δt
y_j = j · Δy
x_i = i · Δx
```

For the default grid recorded in the note, `nx = 51`, `ny = 26`, `101` time levels, `Δx = Δy = 2 mm`, and `Δt = 0.1 s`.

The array is flattened with the `x` index changing fastest. For a 2D grid, the zero-based CSV row number, excluding the header, is:

```text
row = (n · ny + j) · nx + i
```

For the 1D case, it is:

```text
row = n · nx + i
```

For the proposed 3D blade grid, the node ID convention is:

```text
node_id_3D = i + nx · (j + ny · k)
```

The 2D CSV fields are ordered by `(time, y, x)`. Keeping this order consistent matters: changing it silently could pair a temperature with the wrong location or time.

### Indexing spot-checks

The Day 1 note reports checking five sample points against the CSV exported from the solver. Each sample's coordinates and temperature matched the corresponding array value.

| Array index `(n, j, i)` | CSV row, zero-based | Coordinates `(x, y, t)` | CSV temperature | Array temperature | Match |
|---|---:|---|---:|---:|---|
| `(0, 0, 0)` | 0 | `(0 mm, 0 mm, 0.0 s)` | `300.0000 K` | `300.0000 K` | Yes |
| `(20, 5, 10)` | 26785 | `(20 mm, 10 mm, 2.0 s)` | `300.0009 K` | `300.0009 K` | Yes |
| `(50, 12, 3)` | 66915 | `(6 mm, 24 mm, 5.0 s)` | `482.2892 K` | `482.2892 K` | Yes |
| `(100, 25, 50)` | 133925 | `(100 mm, 50 mm, 10.0 s)` | `300.0000 K` | `300.0000 K` | Yes |
| `(3, 2, 7)` | 4087 | `(14 mm, 4 mm, 0.3 s)` | `300.0000 K` | `300.0000 K` | Yes |

The note reports that all five samples matched. It also records `133,926` rows in the 2D CSV and `5,151` rows in the 1D CSV.

## 3. What this means for the PINN

The input order needs to be agreed before training: use `(x, t)` for 1D and `(x, y, t)` for 2D. The solver's array order `(time, y, x)` is a storage convention and should not be confused with the model's input order.

The note recommends scaling coordinates to roughly `[0, 1]`, for example `x/L`, `y/W`, and `t/10 s`, and scaling temperature as `(T - 300)/500`. Without scaling, inputs ranging from hundredths of a metre to ten seconds sit alongside temperatures in the hundreds of kelvin, which can make optimization harder.

It also compares the diffusion timescale with the domain size. For the stated values, `αt/L² ≈ 0.0049` for the rod and `αt/W² ≈ 0.0195` for the plate over ten seconds. These ratios suggest that heat spreads only a relatively short distance during the simulated window. The note therefore recommends sampling enough points near the heated edge, where the temperature changes most.

As an initial baseline, the document proposes training a small PyTorch MLP with a `tanh` activation on `reference_1d.csv`, then checking predictions at points not used for training. The physics-loss term is a later addition, so the baseline can show what the equation-based constraint contributes.


