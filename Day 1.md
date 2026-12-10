# Day 1 (Thu 10 Dec 2026): Shankar

**Role:** geometry, grids and visualisation
**Today's focus:** understanding coordinates, discretisation and scalar fields before writing any grid or viewer code

## Why I started here

Everything I build later depends on three basic ideas: the grids on Day 2, the 3D grid on Day 3 and the blade viewer after that. If I get the conventions wrong now, my grids won't line up with the solver or Pavan's model. So today I learned the ideas properly, then worked out how they apply to our grids.

## The three ideas, as I understand them

**Coordinates** are how we name a position: x = 14 mm along the rod, y = 4 mm across the plate, z for height. The whole team uses SI units, so metres and seconds in the code, even when I talk in mm.

**Discretisation.** A computer can't store the temperature at every point of a real object, because there are infinitely many. So we pick a finite set of points (nodes) and only keep values there. If the points are evenly spaced, that's a structured grid, which is what we have for the rod and the plate. A curved turbine blade won't fit a neat grid. It will need an unstructured mesh made of triangles or tetrahedra, which comes later.

**A scalar field** is one number per node. For us that's temperature in kelvin. In code it's just an array. Plotting it means mapping each number to a colour.

## How the grid is built

- Each axis is `numpy.linspace(0, length, points)`. Both ends are included, so the spacing is `length / (points − 1)`.
  - Rod / plate length: L = 0.1 m with nx = 51 gives **Δx = 2 mm**.
  - Plate width: W = 0.05 m with ny = 26 gives **Δy = 2 mm**.
- Time: the 10 s run is split into equal steps of at most 0.1 s.
- Results are stored as `[time, y, x]`. So x changes fastest, both in memory and in exported CSV files. My grids need to follow the same order.

To keep node numbers consistent, I'm proposing the rule **id = i + nx·j** in 2D, with i along x and j along y. For 3D: **id = i + nx·(j + ny·k)**. Pavan still has to confirm this on Day 2.

![Node numbering on a 6 × 4 grid](node_numbering.png)

## How big does it get?

I worked out the sizes to see when memory starts to matter (101 time levels, 64-bit floats):

| | Rod (1D) | Plate (2D) | Possible blade box (3D) |
| --- | --- | --- | --- |
| Points per axis | 51 | 51 × 26 | 51 × 26 × 26 |
| Spacing | 2 mm | 2 mm × 2 mm | 2 mm each way |
| Nodes per time level | 51 | 1,326 | 34,476 |
| Values over 101 time levels | 5,151 | 133,926 | 3,482,076 |
| Memory | ~40 KB | ~1.1 MB | ~27.9 MB |

The 1D and 2D cases are tiny. Even the 3D box is fine on a laptop. A real blade mesh will need many more nodes, and that's where the Week 4 GPU work comes in.

I also checked stability for the 3D case. With 2 mm spacing in all three directions, the explicit scheme's limit is Δx² / (6·α) ≈ **0.137 s**. A 0.1 s step stays under it, so a 3D extension wouldn't break the solver.

## What the plate result looks like

I plotted the default plate set-up at t = 10 s: 100 × 50 mm, left edge heated, top and bottom insulated.

![Default plate at 10 s](plate_10s.png)

The field is exactly the same in every row. The top and bottom edges are insulated and the heated edge is uniform, so nothing changes along y. That's correct physics, but it's not a good test for a 2D viewer, because a y/x mix-up would look identical. We need a case that actually varies in both directions.

## How I plan to build the viewer

The brief asks for a React app with a 3D canvas that shows the blade and later colours it by temperature. My plan:

- React + Vite, with Three.js through **react-three-fiber**, and orbit controls so the model can be rotated.
- Keep the mesh as a Three.js `BufferGeometry`: one array of vertex positions and one array of vertex colours.
- Colour from temperature: `s = (T − Tmin) / (Tmax − Tmin)`, then a colour map. I'll use **one fixed scale (300–800 K)** for every frame. Otherwise each time step rescales itself and the frames can't be compared.
- Until we have real blade CAD, show a simple extruded airfoil (or a box) and label it clearly as a placeholder.

## What I need from the others

- **Pavan:** confirm the node-ID formula and axis order (Day 2).
- **Babur:** sample arrays and a test case that varies in both x and y (Day 4).
- **Ritika:** blade dimensions, and a CAD source whose licence lets us use it (Day 6).
- **Me:** install Node.js (current LTS) and npm.

## Next

- **Day 2:** a function that returns the 1D rod and 2D plate grids in the agreed order (x fastest), plus an empty React canvas with camera controls.
- **Day 3:** extend the grid to 3D and test that my indices match Pavan's node-ID formula.

## What I checked myself

- Grid spacing: 0.1 m / 50 = 2 mm and 0.05 m / 25 = 2 mm.
- Node counts and memory in the table: nodes × 101 time levels × 8 bytes.
- 3D stability limit: Δx² / (6·α) with Δx = 2 mm and α = 4.88 × 10⁻⁶ m²/s gives 0.137 s.
- Default plate at 10 s: 101 time levels on a 26 × 51 grid, and zero variation along y.
 