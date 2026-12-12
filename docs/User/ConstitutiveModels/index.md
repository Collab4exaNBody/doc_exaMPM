---
icon: material/function-variant
---

# Constitutive Models

The constitutive models update the strain and the stress of the material points at step 4 of the
[time scheme](../NumericalScheme/index.md). They are listed in the hook `mpm_constitutive_model`, one operator per
group of material points:

```yaml linenums="1"
mpm_constitutive_model:
  - hooke_elasticity: { group: 0, young: 200.0e8, poisson: 0.42 }
  - mohr_coulomb: { group: 1, young: 70.0e6, poisson: 0.42, friction_angle: 0.5, cohesion: 50., dilatancy_angle: 0.05 }
```

`group: -1` (the default) applies the model to all the material points. A group with no model keeps its stress.

## Strain increment

The small strain models (`mohr_coulomb`, `hooke_elasticity`) start from the same strain increment, computed from the nodal velocities $\mathbf{v}_I = \mathbf{q}_I / m_I$
of the nodes heavier than `tolmass`:

$$
\Delta\varepsilon_p = \frac{\Delta t}{2} \sum_I \left(\mathbf{v}_I \otimes \nabla N_I(\mathbf{x}_p)
+ \nabla N_I(\mathbf{x}_p) \otimes \mathbf{v}_I\right),
\qquad \varepsilon_p \leftarrow \varepsilon_p + \Delta\varepsilon_p .
$$

<div class="center-table" markdown>

| Model | Operator | mpmxdem |
| :--- | :--- | :--- |
| [Mohr-Coulomb](mohr_coulomb.md) | `mohr_coulomb` | `MohrCoulomb` |
| [Linear elasticity](hooke_elasticity.md) | `hooke_elasticity` | `HookeElasticity` |
| [Von Mises, finite strain](von_mises.md) | `von_mises` | — |
| [Linear Perzyna](perzyna.md) | `perzyna` | — |
| [Norton-Bingham](norton_bingham.md) | `norton_bingham` | — |
| [Johnson-Cook](johnson_cook.md) | `johnson_cook` | — |
| [Any MFront behaviour](mfront.md) (MGIS, optional) | `mfront` | — |

</div>

All the models run on the GPU, except `mfront` (CPU).

## Large deformations

- `von_mises` and its viscoplastic versions (`perzyna`, `norton_bingham`, `johnson_cook`) use the deformation gradient increment $\Delta F = I + \Delta t\,L$ instead of $\Delta\varepsilon$ and
  need `mpm_kinematics: update_deformation` (see [Numerical Scheme](../NumericalScheme/index.md#kinematics)).
- `mohr_coulomb` with `objective_rate: true` first rotates its state by the spin (Jaumann rate).
- `hooke_elasticity` is small strain only.
- `mfront` reads the kind of behaviour from the MFront library: small strain (strain increment, optional Jaumann
  rotation) or finite strain (deformation gradient, needs `update_deformation`). See [MFront behaviours](mfront.md).
