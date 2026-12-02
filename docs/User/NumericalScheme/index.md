---
icon: material/timer-sand
---

# Numerical Scheme

One time step is the batch `mpm_modified_lagrangian`, mpmxdem's `ModifiedLagrangian::advanceOneStep` split into
operators. Notations: $p$ material points, $I$ nodes, $N_I = N_I(\mathbf{x}_p)$.

<div class="center-table" markdown>

| # | Operator | Computation |
| :---: | :--- | :--- |
| A | `obstacles_reset` | obstacle force and moment set to 0, acceleration set to gravity |
| | `zero_particle_force` | material point contact forces set to 0 |
| | `reset_nodes` | nodal values of the previous step set to 0, list of the [active nodes](../Grid/index.md#active-nodes) |
| B | `obstacles_predict` | obstacle motion: position and first half velocity update (free), $\mathbf{x} \mathrel{+}= \mathbf{v}\Delta t$ (imposed velocity) |
| 0 | `update_mass` | $m_p = \rho_p V_p$ |
| 1 | `p2g_mass` | $m_I = \sum_p N_I\, m_p$ (aborts if a material point is outside the grid) |
| 2 | `p2g_internal_forces` | $\mathbf{f}_I = \sum_p \left(-V_p\,(\sigma_p - q_p I) \nabla N_I + m_p\,\mathbf{g}\,N_I\right)$, $q_p$: [artificial viscosity](#artificial-viscosity), 0 by default |
| 2b | `contact_forces` | material point-obstacle contact forces ([contact law](../Obstacles/contact_law.md)) |
| C | `obstacles_correct` | second half velocity update of the free obstacles |
| | `p2g_contact_forces` | $\mathbf{f}^b_I = \sum_p N_I\,\mathbf{f}_p$ |
| 3 | `grid_momentum_rate` | $\dot{\mathbf{q}}_I = \mathbf{f}^b_I + \mathbf{f}_I$, $\mathbf{q}_I \mathrel{+}= \dot{\mathbf{q}}_I\,\Delta t$ |
| | `mpm_grid_bc` | [grid boundary conditions](#grid-boundary-conditions), `nop` by default |
| | `mpm_velocity_update` | 3a and 3b below by default, see [velocity transfer](#velocity-transfer) |
| 3a | `g2p_velocity` | $\mathbf{v}_p \mathrel{+}= \Delta t \sum_I N_I\, \dot{\mathbf{q}}_I / m_I$ |
| 3b | `p2g_momentum` | $\mathbf{q}_I = \sum_p N_I\, m_p \mathbf{v}_p$ (nodal momentum recomputed from the updated velocities) |
| | `mpm_grid_bc` | same as above |
| 4 | `mpm_constitutive_model` | strain increment and stress ([constitutive models](../ConstitutiveModels/index.md)) |
| | `mpm_artificial_viscosity` | [artificial viscosity](#artificial-viscosity), `nop` by default |
| 4a | `mpm_kinematics` | volume and density ([kinematics](#kinematics)) |
| 5 | `g2p_position` | $\mathbf{x}_p^{prev} = \mathbf{x}_p$, $\mathbf{x}_p \mathrel{+}= \Delta t \sum_I N_I\, \mathbf{q}_I / m_I$ |

</div>

Sums over $I$ only use the nodes heavier than `tolmass`. The list of cells holding material points (`update_mp_cells`)
is built once, in `mpm_init`.

## Velocity transfer

The hook `mpm_velocity_update` selects how the grid and the material points exchange velocities:

- `mpm_velocity_flip` (default): mpmxdem's scheme, steps 3a and 3b. The nodal momentum already holds
  $\dot{\mathbf{q}}_I\Delta t$ when the updated particle momentum is added to it: the last increment counts twice.
- `mpm_velocity_pic_flip`: the momentum of the material points is added to the grid first, then
  $\mathbf{v}_p = (1 - \alpha)\,\mathbf{v}_p^{FLIP} + \alpha \sum_I N_I\, \mathbf{q}_I / m_I$, $\alpha$ = `pic_fraction` per step (0.01).
- `mpm_velocity_apic`: same order, with $\mathbf{v}_p = \sum_I N_I\, \mathbf{q}_I / m_I$ and an affine matrix $C_p$ (`mp_C`):
  $\mathbf{q}_I = \sum_p N_I\, m_p \left(\mathbf{v}_p + C_p\,(\mathbf{x}_I - \mathbf{x}_p)\right)$ (Jiang et al., 2015).

```yaml
mpm_velocity_update: mpm_velocity_apic
```

## Kinematics

The hook `mpm_kinematics` selects the volume update, for all the material points:

- `update_volume` (default): mpmxdem's update, $V_p \leftarrow V_p\,(1 + \Delta\varepsilon_{xx} + \Delta\varepsilon_{yy})$
  (see the quirks below).
- `update_deformation`: finite strain, with the velocity gradient $L_p = \sum_I \mathbf{v}_I \otimes \nabla N_I$,
  $\mathbf{v}_I = \mathbf{q}_I / m_I$:

    $$
    \Delta F = I + \Delta t\,L_p, \qquad F_p \leftarrow \Delta F\,F_p, \qquad
    V_p \leftarrow \det(\Delta F)\,V_p, \qquad \rho_p \leftarrow \rho_p / \det(\Delta F),
    $$

    so that $V_p = \det(F_p)\,V_p^0$. Needed by [`von_mises`](../ConstitutiveModels/von_mises.md).

```yaml
mpm_kinematics: update_deformation
```

## Artificial viscosity

For shocks, the hook `mpm_artificial_viscosity` adds a viscous pressure in compression
($d = -\operatorname{tr} L_p > 0$), with $h$ the cell size and $c$ the P-wave speed:

$$
q_p = \rho_p\, h\, d\, (c_2\, h\, d + c_1\, c) .
$$

```yaml
mpm_artificial_viscosity:
  - artificial_viscosity: { sound_speed: 4586. , linear: 0.2 , quadratic: 1.5 }   # defaults: linear 0.06, quadratic 1.5
```

`q_p` (`mp_visc_p`) is used by `p2g_internal_forces` at the next step and is not part of `mp_stress`.

## Grid boundary conditions

The hook `mpm_grid_bc` runs after each update of the nodal momentum. `slip_walls` sets the normal momentum (and its
rate) to 0 on the nodes on or beyond walls normal to the axes: frictionless rigid walls, or symmetry planes. Place the
walls on node planes; the walls that are not given are at infinity.

```yaml
mpm_grid_bc:
  - slip_walls: { lower: [ -1.0 , 20.0e-6 , 20.0e-6 ], upper: [ 1.0 , 60.0e-6 , 60.0e-6 ] }
```

!!! info "Reproduced mpmxdem quirks"

    The scheme is reproduced as is, including:

    - the default volume update (`update_volume`) uses only $\Delta\varepsilon_{xx} + \Delta\varepsilon_{yy}$ (2D formula) of
      `mp_delta_strain`, which neither `mohr_coulomb` nor `hooke_elasticity` fills (as in mpmxdem): the volume and
      the density of the material points stay constant;
    - the gravity only enters the first half velocity update of the free obstacles.

!!! note "Reproducibility"

    `p2g_*` and `contact_forces` sum with atomic additions: two identical multi-threaded or GPU runs differ by
    round-off (about $10^{-3}$ relative on the obstacle force after the impact of the sphere example).
