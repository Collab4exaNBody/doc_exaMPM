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
| 2 | `p2g_internal_forces` | $\mathbf{f}_I = \sum_p \left(-V_p\,\sigma_p \nabla N_I + m_p\,\mathbf{g}\,N_I\right)$ |
| 2b | `contact_forces` | material point-obstacle contact forces ([contact law](../Obstacles/contact_law.md)) |
| C | `obstacles_correct` | second half velocity update of the free obstacles |
| | `p2g_contact_forces` | $\mathbf{f}^b_I = \sum_p N_I\,\mathbf{f}_p$ |
| 3 | `grid_momentum_rate` | $\dot{\mathbf{q}}_I = \mathbf{f}^b_I + \mathbf{f}_I$, $\mathbf{q}_I \mathrel{+}= \dot{\mathbf{q}}_I\,\Delta t$ |
| 3a | `g2p_velocity` | $\mathbf{v}_p \mathrel{+}= \Delta t \sum_I N_I\, \dot{\mathbf{q}}_I / m_I$ |
| 3b | `p2g_momentum` | $\mathbf{q}_I = \sum_p N_I\, m_p \mathbf{v}_p$ (nodal momentum recomputed from the updated velocities) |
| 4 | `mpm_constitutive_model` | strain increment and stress ([constitutive models](../ConstitutiveModels/index.md)) |
| 4a | `mpm_kinematics` | volume and density ([kinematics](#kinematics)) |
| 5 | `g2p_position` | $\mathbf{x}_p^{prev} = \mathbf{x}_p$, $\mathbf{x}_p \mathrel{+}= \Delta t \sum_I N_I\, \mathbf{q}_I / m_I$ |

</div>

Sums over $I$ only use the nodes heavier than `tolmass`. The list of cells holding material points (`update_mp_cells`)
is built once, in `mpm_init`.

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

!!! info "Reproduced mpmxdem quirks"

    The scheme is reproduced as is, including:

    - the default volume update (`update_volume`) uses only $\Delta\varepsilon_{xx} + \Delta\varepsilon_{yy}$ (2D formula) of
      `mp_delta_strain`, which neither `mohr_coulomb` nor `hooke_elasticity` fills (as in mpmxdem): the volume and
      the density of the material points stay constant;
    - the gravity only enters the first half velocity update of the free obstacles.

!!! note "Reproducibility"

    `p2g_*` and `contact_forces` sum with atomic additions: two identical multi-threaded or GPU runs differ by
    round-off (about $10^{-3}$ relative on the obstacle force after the impact of the sphere example).
