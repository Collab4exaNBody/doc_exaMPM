---
icon: material/function-variant
---

# Constitutive Model

The hook `mpm_constitutive_model` is called at each time step to compute the strain increment and update the stress
of the material points. It is a batch: list one model per material point group.

```yaml linenums="1"
mpm_constitutive_model:
  - mohr_coulomb: { group: 0, young: 8.0e6, poisson: 0.42, friction_angle: 0.7, cohesion: 1e4, dilatancy_angle: 0.05 }
```

| Parameter | Description | Default |
| :--- | :--- | ---: |
| `group` | material point group using this model, `-1` for all | `-1` |
| `young` | Young modulus (Pa) | `200e6` |
| `poisson` | Poisson ratio | `0.2` |
| `friction_angle` | friction angle (rad) | `0.5` |
| `cohesion` | cohesion (Pa) | `0` |
| `dilatancy_angle` | dilatancy angle (rad) | `0.3` |
| `objective_rate` | Jaumann rotation of the state first, for large rotations (`false`: as mpmxdem) | `false` |

Three models are available: `mohr_coulomb`, `hooke_elasticity` (linear elasticity) and `von_mises` (finite strain
plasticity of metals, to use with `mpm_kinematics: update_deformation`). A two-material deck looks like:

```yaml linenums="1"
mpm_constitutive_model:
  - hooke_elasticity: { group: 0, young: 200.0e8, poisson: 0.42 }
  - mohr_coulomb: { group: 1, young: 70.0e6, poisson: 0.42, friction_angle: 0.5, cohesion: 50., dilatancy_angle: 0.05 }
```

Any MFront behaviour can also be used with the `mfront` operator if exaMPM was built with MGIS
([MFront behaviours](../../User/ConstitutiveModels/mfront.md)).

See [Constitutive Models](../../User/ConstitutiveModels/index.md).
