---
icon: lucide/grid-3x3
---

# Background Grid

## Nodes on exaNBody cells

The MPM background grid is a regular grid of cubic elements of size $h$. exaMPM stores it in exaNBody's
**grid cell values** with one node per cell: node $(i, j, k)$ is the centre of cell $(i, j, k)$, at
$\mathbf{x}_I = (i h, j h, k h)$ when the domain starts at $-h/2$ (see [Domain](../../Beginner/StarterPack/2_domain.md)).

`init_nodes` (in `mpm_init`) adds the nodal fields:

<div class="center-table" markdown>

| Field | Components | Meaning (mpmxdem name) |
| :--- | :---: | :--- |
| `mpm_mass` | 1 | nodal mass $m_I$ (`mass`) |
| `mpm_q` | 3 | nodal momentum $\mathbf{q}_I$ (`q`) |
| `mpm_qdot` | 3 | nodal momentum rate $\dot{\mathbf{q}}_I$ (`qdot`) |
| `mpm_f` | 3 | internal and gravity forces $\mathbf{f}_I$ (`f`) |
| `mpm_fb` | 3 | contact (boundary) forces $\mathbf{f}^b_I$ (`fb`) |

</div>

The nodal values are reset at each step (`reset_nodes`, see [below](#active-nodes)).

## Shape functions

The default is mpmxdem's `RegularHexahedronLinear`: the 8 nodes of the element that contains the material point, with
trilinear shape functions

$$
N_I(\mathbf{x}_p) = \prod_{d \in \{x,y,z\}} \left(1 - \frac{|x_{p,d} - x_{I,d}|}{h}\right),
\qquad
\frac{\partial N_I}{\partial x} = -\frac{\operatorname{sign}(x_p - x_I)}{h}
\left(1 - \frac{|y_p - y_I|}{h}\right)\left(1 - \frac{|z_p - z_I|}{h}\right).
$$

Their gradient jumps when a material point changes cell, which makes the stress noisy. Two other shape functions, with
27 nodes and a continuous gradient, are selected by a global value:

```yaml
global:
  shape_function: gimp     # linear (default), bspline or gimp
```

- `bspline`: quadratic B-splines, on the 3 closest nodes in each direction.
- `gimp`: linear functions averaged over the box of the material point. The box starts as the cube of the material point
  and is stretched by `update_deformation` (`mp_lp`); it is limited to one cell. With a box of one cell, `gimp` is `bspline`.

The material points must stay at least half a cell away from the edge of the nodes. The walls of `slip_walls` are only
zeroed on and beyond the wall (the nodes beyond are not mirrored).

Nodes lighter than `tolmass` (slot of `parameters`, default `1e-6`) are ignored in the grid-to-particle transfers.

## Cells holding material points

Most cells of an MPM grid hold no material point. `update_mp_cells` lists the cells that hold some (slot `mp_cells`)
once, in `mpm_init`, and every per-material-point kernel loops over these cells only.

!!! info "Material points are not re-binned"

    Material points stay in the cell where they were created; their nodes are always found from their position.
    This is why MPI is not supported yet, and why `mp_cells` is not refreshed during the time loop. Run
    `update_mp_cells` again after any operator that moves material points between cells.

## Active nodes

Most nodes of a large grid are also far from any material point (config#A1: 2.2 million nodes for 8740 material
points). At each step, `reset_nodes`

1. sets to 0 the nodes written by the previous step (every node at the first call, or if the grid was resized);
2. lists in the slot `active_nodes` the nodes of the shape function stencils of the material points: the only nodes
   P2G writes during the step.

`grid_momentum_rate` and `simulation_state` only loop over `active_nodes`.

!!! warning

    Only the nodes of `active_nodes` are zeroed at the next step: no operator may write nodal values elsewhere, and
    material points must not move between `reset_nodes` and the last P2G operator.
